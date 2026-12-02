"""Optional embedding adapters. No implicit downloads or network authorization."""
import ipaddress
import json
import math
import os
import struct
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from .common import Error

MAX_DIM = 4096
BATCH = 16
MAX_RESPONSE = 8 * 1024 * 1024


def normalize(values):
    if not isinstance(values, (list, tuple)) or not 1 <= len(values) <= MAX_DIM:
        raise Error('Invalid embedding dimensions (expected 1–4096).')
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in values):
        raise Error('Embedding must contain numeric values.')
    try:
        vals = [float(v) for v in values]
        norm = math.hypot(*vals)
    except (OverflowError, ValueError):
        raise Error('Invalid embedding values.') from None
    if not math.isfinite(norm) or norm == 0:
        raise Error('Embedding must be finite and nonzero.')
    return tuple(v / norm for v in vals)


def pack(v):
    return struct.pack('<' + 'f' * len(v), *v)


def unpack(blob, dim):
    if not 1 <= dim <= MAX_DIM or len(blob) != dim * 4:
        raise Error('Invalid cached vector; rebuild the semantic cache.')
    return normalize(struct.unpack('<' + 'f' * dim, blob))


def cosine(a, b):
    if len(a) != len(b):
        raise Error('Embedding dimension changed; rebuild with a new model revision.')
    return max(-1.0, min(1.0, sum(x*y for x,y in zip(a,b))))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise Error('Embedding endpoint redirects are not allowed.')


def endpoint_url(raw):
    try:
        p = urllib.parse.urlsplit(raw)
        host = p.hostname
        _ = p.port
        loopback = host == 'localhost' or (host is not None and _is_loopback(host))
        if (not host or p.username is not None or p.password is not None or p.query or p.fragment
                or not p.path or (p.scheme != 'https' and not (p.scheme == 'http' and loopback))):
            raise ValueError()
    except ValueError:
        raise Error('Use an explicit HTTPS embedding endpoint (HTTP only for loopback), without credentials, query or fragment.') from None
    return raw


def _is_loopback(host):
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


class HTTPProvider:
    def __init__(self, identity):
        self.identity = identity
        # Disable implicit environment proxies. Never follow redirects with input or credentials.
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())

    def embed(self, texts):
        headers = {'Content-Type':'application/json', 'Accept':'application/json'}
        key = os.environ.get('PAIOS_EMBEDDING_API_KEY')
        if key:
            headers['Authorization'] = 'Bearer ' + key
        req = urllib.request.Request(self.identity['endpoint'], data=json.dumps({
            'model':self.identity['model'], 'input':texts, 'encoding_format':'float'
        }).encode('utf-8'), headers=headers, method='POST')
        try:
            with self.opener.open(req, timeout=30) as response:
                raw = response.read(MAX_RESPONSE+1)
            if len(raw) > MAX_RESPONSE:
                raise Error('Embedding response exceeded size limit.')
            data = json.loads(raw)['data']
            if not isinstance(data,list) or len(data)!=len(texts):
                raise Error('Unexpected embedding response count.')
            indices = [item['index'] for item in data]
            if any(type(i) is not int for i in indices) or sorted(indices)!=list(range(len(texts))):
                raise Error('Invalid embedding response indices.')
            return [item['embedding'] for item in sorted(data,key=lambda x:x['index'])]
        except urllib.error.HTTPError as e:
            raise Error(f'Embedding endpoint returned HTTP {e.code}; inspect provider configuration separately.') from None
        except (urllib.error.URLError, OSError, ValueError, TypeError, KeyError, UnicodeError):
            raise Error('Embedding request failed or returned invalid JSON; no response body logged.') from None


class LocalProvider:
    def __init__(self, identity):
        self.identity = identity
        self.model = None

    def embed(self,texts):
        try:
            if self.model is None:
                from sentence_transformers import SentenceTransformer
                self.model = SentenceTransformer(self.identity['model'], local_files_only=True, trust_remote_code=False, device='cpu')
            return self.model.encode(texts, batch_size=BATCH, show_progress_bar=False, convert_to_numpy=True).tolist()
        except ImportError:
            raise Error('Optional sentence-transformers package is not installed; use a trusted local environment or keyword search.') from None
        except Exception:
            raise Error('Local embedding model failed; verify trusted model files and package compatibility.') from None


def identity(a):
    if not a.provider or not a.model or not a.revision:
        raise Error('Specify --provider, --model and --revision explicitly.')
    if any(len(x)>512 or '\0' in x for x in (a.model,a.revision)):
        raise Error('Invalid model or revision identifier.')
    ident={'provider':a.provider,'model':a.model,'revision':a.revision,'chunker':1}
    if a.provider=='http':
        if not a.allow_network or not a.endpoint:
            raise Error('HTTP embeddings require --endpoint and --allow-network on each invocation; text may be transmitted and billed.')
        ident['endpoint']=endpoint_url(a.endpoint)
    elif a.provider=='local':
        if a.endpoint or a.allow_network:
            raise Error('Local provider does not accept HTTP options.')
        p=Path(a.model).expanduser().resolve()
        if not p.is_dir():
            raise Error('Local model must be an existing trusted model directory; no automatic download.')
        ident['model']=str(p)
    else:
        raise Error('Unknown embedding provider.')
    return ident


def provider(ident):
    return HTTPProvider(ident) if ident['provider']=='http' else LocalProvider(ident)


def embed(p,texts,dim=None):
    result=p.embed(texts)
    if len(result)!=len(texts):
        raise Error('Embedding count mismatch.')
    vectors=[normalize(v) for v in result]
    if any(len(v)!=(dim or len(vectors[0])) for v in vectors):
        raise Error('Embedding dimension mismatch; use a consistent model revision.')
    return vectors
