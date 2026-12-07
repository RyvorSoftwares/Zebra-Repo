# Ryvor Legacy Apps

Zebra/Cydia APT repository for jailbroken legacy iOS. Public endpoint: https://zebra.ryvor.co.uk/. Cloudflare Pages project: ryvor-legacy-repo.

Place verified ARMv7 rootful .deb packages under debs/. Run python3 scripts/build.py to generate dist/ and its APT indexes, checksums and catalogue. Do not commit dist/.

GitHub Actions builds the site on main pushes. Set CLOUDFLARE_API_TOKEN (Pages Write for the account) and CLOUDFLARE_ACCOUNT_ID repository secrets to enable deployment. Without credentials, it generates a downloadable artifact only. The repository is public and indexes are currently unsigned.

CueSheet source: https://github.com/RyvorSoftwares/CueSheet. Only publish a successfully built and verified package.
