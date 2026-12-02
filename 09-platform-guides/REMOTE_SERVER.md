# Remote server setup

**PAIOS v1.1 | Documentation guide**

1. Use an authorized account on a server with approved SSH access. Prefer key-based authentication and verify the host key using a trusted source. Do not disable host verification.
2. Transfer the reviewed ZIP using your approved SFTP/SCP client or clone a private repository. Extract to a fresh staging directory as an unprivileged user. On Linux use the [Linux setup](LINUX.md); on other hosts use their appropriate guide.
3. Set private workspace permissions and grant agent access only to the project. Keep credentials and service configuration outside the PAIOS core.
4. Start an agent in the project directory if supported on that host. Give the actual server path to the instructions. Check dependencies and network permissions before running tests.
5. Save status and commit/transfer approved files at session end. A terminal multiplexer can help maintain an interactive session, but PAIOS does not start persistent jobs or services by itself.

For a production server, use a separate development environment whenever possible. Do not run agents as root or allow unrestricted production writes. Apply existing deployment, backup and change-control requirements. Verify that project state can be resumed after a new SSH session.
