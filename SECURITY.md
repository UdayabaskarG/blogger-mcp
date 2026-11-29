# Security Policy

## Supported versions

This project is pre-release (Stage 1 scaffold). Security fixes will apply to the latest `main` once releases exist.

## Reporting a vulnerability

Please **do not** open a public GitHub issue for security reports.

Email the maintainer via the contact method listed on the GitHub profile for [UdayabaskarG](https://github.com/UdayabaskarG), or use GitHub's private vulnerability reporting if enabled for this repository.

Include:

- Description of the issue
- Steps to reproduce
- Potential impact
- Any suggested fix

## Secrets

Never commit:

- `.env`
- `credentials.json`
- `token.json`
- OAuth client secrets or refresh tokens

Use `.env.example` as a template only.
