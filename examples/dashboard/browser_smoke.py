"""Optional Chromium/Playwright end-to-end smoke test; disposable data only.
Run from the PAIOS root with Playwright and Chromium installed.
Set PAIOS_CHROMIUM to the browser executable, or use installed Playwright Chromium.
"""
import argparse
import os
import sys
import tempfile
import threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from paios_core.dashboard import Server, call
from paios_core.cli import parser, execute
from playwright.sync_api import sync_playwright


def main():
    p=argparse.ArgumentParser(); p.add_argument('--screenshot'); args=p.parse_args()
    with tempfile.TemporaryDirectory(prefix='paios-dashboard-demo-') as tmp:
        w=Path(tmp)/'workspace'; call(w,'init',{},True)
        for name,desc,template in [('startup-intelligence','Discover business opportunities from permitted data sources.','agentic'),('osint-platform','Organize and explore open-source intelligence.','standard'),('support-agent','Prototype an AI-assisted support workflow.','commercial')]:
            call(w,'project.new',{'project':name,'description':desc,'template':template},True)
        (w/'projects/startup-intelligence/docs/pipeline.md').write_text('# Collection pipeline\nA collector normalizes incoming records.\n',encoding='utf-8')
        call(w,'knowledge.index',{'projects':['startup-intelligence']},True)
        for name,role,cap in [('researcher','Research specialist','research'),('architect','System architect','architecture'),('developer','Implementation specialist','development')]:
            call(w,'agent.register',{'name':name,'role':role,'projects':['startup-intelligence'],'capabilities':[cap]},True)
        for cap,obj,ag in [('research','Compare permitted data sources','researcher'),('architecture','Specify data collection interface','architect'),('development','Implement a collector prototype','developer')]:
            call(w,'task.delegate',{'project':'startup-intelligence','capability':cap,'objective':obj,'acceptance':'Provide evidence and limitations.','agent':ag},True)
        execute(parser().parse_args(['--workspace',str(w),'workflow','register','examples/workflows/project-kickoff.json']))
        run=call(w,'workflow.run',{'name':'project-kickoff','inputs':'{"project":"review-demo","objective":"Review kickoff"}'},True)
        server=Server(w,0); t=threading.Thread(target=server.serve_forever,daemon=True); t.start()
        try:
            with sync_playwright() as pw:
                options={'headless':True,'args':['--no-sandbox']}
                if os.environ.get('PAIOS_CHROMIUM'): options['executable_path']=os.environ['PAIOS_CHROMIUM']
                b=pw.chromium.launch(**options); page=b.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
                errors=[]; page.on('pageerror',lambda e: errors.append(str(e)))
                page.goto(server.origin+'/'); page.get_by_text('Registered projects',exact=True).wait_for(); page.get_by_text('Compare permitted data sources',exact=True).wait_for()
                if args.screenshot: page.screenshot(path=args.screenshot,full_page=True)
                nav=page.get_by_role('navigation',name='Workspace navigation'); nav.get_by_role('button',name='Projects').click(); page.get_by_role('button',name='Create project',exact=True).click(); page.get_by_label('Project slug *',exact=True).fill('browser-test'); page.get_by_role('button',name='Confirm & execute').click(); assert not (w/'projects/browser-test').exists()
                page.get_by_label('I reviewed this operation and authorize the workspace change.').check(); page.get_by_role('button',name='Confirm & execute').click(); page.get_by_text('Operation returned. Inspect the result before continuing.').wait_for(); assert (w/'projects/browser-test/.paios/project.json').exists()
                nav.get_by_role('button',name='Knowledge').click(); page.get_by_role('button',name='Search indexed knowledge').click(); page.get_by_label('Search query *').fill('collector'); page.get_by_role('button',name='Run / refresh').click(); page.get_by_role('cell',name='Collection pipeline').wait_for(); page.get_by_role('button',name='Inspect',exact=True).click(); page.get_by_text('Full JSON record',exact=True).count(); page.locator('pre').wait_for(); assert 'Collection pipeline' in page.locator('pre').inner_text()
                # Explicit approval with exact hash, then resume separately.
                nav.get_by_role('button',name='Approvals').click(); page.get_by_text('project-kickoff',exact=True).wait_for(); page.get_by_role('button',name='Approve exact workflow step').click(); page.get_by_label('Record identifier *').fill(run['id']); page.get_by_label('Step ID *').fill('create'); page.get_by_label('Exact SHA-256 fingerprint *').fill(run['steps']['create']['approval_sha256']); page.get_by_label('Reviewer *').fill('Browser fixture'); page.get_by_label('Review / recovery notes *').fill('Fixture reviewed'); page.get_by_label('I reviewed this operation and authorize the workspace change.').check(); page.get_by_role('button',name='Confirm & execute').click(); page.get_by_text('Operation returned. Inspect the result before continuing.').wait_for(); assert not (w/'projects/review-demo').exists()
                nav.get_by_role('button',name='Workflows').click(); page.get_by_role('button',name='Resume run').click(); page.get_by_label('Record identifier *').fill(run['id']); page.get_by_label('I reviewed this operation and authorize the workspace change.').check(); page.get_by_role('button',name='Confirm & execute').click(); page.get_by_text('Operation returned. Inspect the result before continuing.').wait_for(); assert (w/'projects/review-demo').exists()
                page.set_viewport_size({'width':390,'height':844}); nav.get_by_role('button',name='Overview').click(); page.get_by_text('Registered projects',exact=True).wait_for(); assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'); assert not errors,errors
                b.close(); print('Chromium smoke: overview, project confirmation and creation, search and inspection, approval and resume, mobile-width layout passed.')
        finally:server.shutdown(); server.server_close(); t.join(3)

if __name__=='__main__':main()
