## Recon Findings:
# Reconnaissance Summary - 

## Server Technologies & Framework

| Component | Details |
|-----------|---------|
| **Web Server** | Kestrel (disclosed in `Server` header) |
| **Framework** | ASP.NET Core |
| **Protocol Support** | HTTP/1.1, HTTP/3 (via `Alt-Svc: h3=":5100"; ma=86400`) |
| **Application** |  |
| **Version** | 10.5 (build 6005.107) - disclosed in HTML `<title>` |

## Hosting Environment

| Attribute | Value |
|-----------|-------|
| **Host** | `host.docker.internal` (192.168.65.254) |
| **Platform** | Docker container on macOS (Darwin) |
| **Ports** | 5100 (Auth), 5200 (Main App), 5101, 5201 also open |
| **TLS** | **Not configured** (HTTP only) |

> Note on hostnames: during local testing you may see the application accessed as `http://localhost:5100/` (browser/UI context) and/or `http://host.docker.internal:5100/` (container networking context). Both refer to the same service in this lab setup.

## Discovered Paths

### Port 5100 (Auth Server)

| Path | Status | Notes |
|------|--------|-------|
| `/Login`, `/login` | 200 | Login form |
| `/` | 200 | Login form POST target (HTML form action observed as `http://localhost:5100/`) |
| `/logout` | 200 | Logout endpoint |
| `/options` | 200 | Configuration endpoint |
| `/favicon.ico` | 200 | Static asset |
| `/welcome` | 302 | Redirects to /login |
| `/oauth/authorize` | 401 | OAuth authorization |
| `/oauth/token` | 401 | OAuth token endpoint |
| `/oauth/revoke` | 401 | OAuth revocation |
| `/oidc/register` | 401 | OIDC registration |
| `/swagger/index.html` | 401 | API docs (auth required) |
| `/.well-known/openid-configuration` | 401 | OIDC config |
| `/.git/HEAD`, `/.git/config` | 401 | Version control artifacts |
| `/admin` | 500 | Admin endpoint (error) |
| `/health` | 500 | Health check (error) |
| `/metrics` | 500 | Metrics endpoint (error) |

### Port 5200 (Main App)

| Path | Status | Notes |
|------|--------|-------|
| `/alive` | 200 | Health check |
| `/swagger/index.html` | 401 | API docs (auth required) |
| `/admin` | 401 | Admin endpoint |
| `/health` | 401 | Health check |
| `/metrics` | 401 | Metrics endpoint |

### Static Assets

- `/assets/favicon.ico`
- `/assets/logo.svg`
- `/styles/authentication.css`
- `/js/authentication/login.js`
- `/util.js`
- `/application.js`

## Cookie Configuration

| Cookie | Attributes |
|--------|------------|
| `X_CSRF-TOKEN-Qardia.Authentication` | `path=/; samesite=strict; httponly` |

## Login Form (Observed)

URL: `http://localhost:5100/` (Auth Server)  
Form name: `authForm`  
Method: `POST`  
Action: `http://localhost:5100/` (effective path: `/`)  

Observed fields:

1. `username` (type: text, autocomplete: `username`, no pattern, not marked required)
2. `password` (type: password, autocomplete: `current-password`, no pattern, not marked required)
3. `force` (type: checkbox, id: `force`, default: `true`)
4. `submitButton` (type: submit, id: `submitButton`, value: `Login`)
5. `__RequestVerificationToken` (type: hidden, anti-CSRF token)

## Security Headers Present

- `X-Frame-Options: Deny`
- `X-Content-Type-Options: nosniff`
- `Referrer-Policy: no-referrer`
- `X-XSS-Protection: 1; mode=block`
- `X-Robots-Tag: noindex, nofollow`
- `Content-Security-Policy` (varies by port)

## Notable Absences

- No CMS detected (custom ASP.NET Core application)
- No HTTPS/TLS configured
- No `robots.txt` or `sitemap.xml` accessible
- No HSTS header
- No Permissions-Policy header
