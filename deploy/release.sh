#!/usr/bin/env bash
set -euo pipefail

revision=${1:-}
if [[ ! $revision =~ ^[0-9a-f]{40}$ ]]; then
    printf 'Expected the reviewed Git revision.\n' >&2
    exit 2
fi

root="$HOME/borsin-personal-site"
repository="$root/repo"
releases="$root/releases"
current="$root/active_release"
remote="https://github.com/bors1n/borsin-personal-site.git"

if [[ ! -f $root/.env || ! -d $repository/.git ]]; then
    printf 'Set up the dedicated checkout and .env on the VPS first.\n' >&2
    exit 2
fi
if [[ $(git -C "$repository" remote get-url origin) != "$remote" ]]; then
    printf 'Unexpected origin in the deployment checkout.\n' >&2
    exit 2
fi

exec 9>"$root/deploy.lock"
flock -x 9

git -C "$repository" fetch --no-tags origin main:refs/remotes/origin/main
if [[ $(git -C "$repository" rev-parse refs/remotes/origin/main) != "$revision" ]]; then
    printf 'This revision is no longer the current main.\n' >&2
    exit 1
fi

mkdir -p "$releases"
release="$releases/$revision"
if [[ ! -d $release ]]; then
    incoming=$(mktemp -d "$releases/.incoming.XXXXXXXX")
    git -C "$repository" archive "$revision" | tar -xf - -C "$incoming"
    mv -- "$incoming" "$release"
fi

compose() {
    local ref=$1
    shift
    SITE_IMAGE="borsin-personal-site:$ref" docker compose \
        --project-name borsin-personal-site \
        --project-directory "$releases/$ref" \
        --file "$releases/$ref/compose.yaml" \
        --env-file "$root/.env" "$@"
}

compose "$revision" build
origin=$(compose "$revision" run --rm --no-deps -T web python -c '
from urllib.parse import urlsplit
from django.conf import settings

origin = urlsplit(settings.SITE_URL)
if (
    origin.scheme != "https"
    or not settings.SECURE_SSL_REDIRECT
    or origin.hostname not in settings.ALLOWED_HOSTS
    or "127.0.0.1" not in settings.ALLOWED_HOSTS
):
    raise SystemExit("Check DJANGO_SITE_URL, DJANGO_HTTPS and DJANGO_ALLOWED_HOSTS.")
print(settings.SITE_URL)
')

if [[ -s $current ]]; then
    previous=$(<"$current")
    if [[ ! $previous =~ ^[0-9a-f]{40}$ || ! -f $releases/$previous/compose.yaml ]]; then
        printf 'The recorded active release is invalid.\n' >&2
        exit 1
    fi
    compose "$previous" exec -T web python manage.py backup
fi

compose "$revision" up --no-build --wait --wait-timeout 120
for path in / /admin/login/ /static/site/site.css; do
    status=$(curl --silent --show-error --fail --max-time 15 \
        --output /dev/null --write-out '%{http_code}' -- "${origin%/}$path")
    if [[ $status != 200 ]]; then
        printf 'HTTPS verification failed for %s (status %s).\n' "$path" "$status" >&2
        exit 1
    fi
done
printf '%s\n' "$revision" > "$current.next"
mv -- "$current.next" "$current"
