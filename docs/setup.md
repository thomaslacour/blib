# Setup

## Git access over SSH

```bash
ssh-keygen -t ed25519 -C "<your email>" -f ~/.ssh/github_blib
git clone git@github.com:thomaslacour/blib.git
cd blib
git config core.sshCommand "ssh -i ~/.ssh/github_blib"
```

Add `~/.ssh/github_blib.pub` on GitHub: Settings › SSH and GPG keys › New SSH key.

If port 22 is blocked, use GitHub over 443 in `~/.ssh/config`:

```
Host github.com
    HostName ssh.github.com
    User git
    Port 443
```

## Domain

The domain is at IONOS and points to GitHub Pages:
[custom domain with IONOS](https://melissahie.com/blog/github-pages-custom-domain-ionos).

## Google indexing

[Search Console](https://search.google.com/search-console?resource_id=sc-domain%3Afestivalbieresbordeaux.fr).
