#!/usr/bin/env bash
# CI runner setup only. Keep Ubuntu suites, components and signing keys intact.
set -euo pipefail

task_sources=()
for task_source in /etc/apt/sources.list.d/ubuntu.sources /etc/apt/sources.list; do
  if [[ -f "$task_source" ]]; then
    sudo sed -i \
      -e 's|http://azure.archive.ubuntu.com/ubuntu|https://archive.ubuntu.com/ubuntu|g' \
      -e 's|https://azure.archive.ubuntu.com/ubuntu|https://archive.ubuntu.com/ubuntu|g' \
      "$task_source"
    task_sources+=("$task_source")
  fi
done

# Current hosted runners use mirror+file URIs, so updating only ubuntu.sources
# would leave the slow Azure mirror active. Keep those URI references intact.
if [[ -f /etc/apt/apt-mirrors.txt ]]; then
  printf '%s\n' 'https://archive.ubuntu.com/ubuntu/' | \
    sudo tee /etc/apt/apt-mirrors.txt >/dev/null
  task_sources+=(/etc/apt/apt-mirrors.txt)
fi
if [[ -f /etc/apt/apt-security-mirrors.txt ]]; then
  printf '%s\n' 'https://security.ubuntu.com/ubuntu/' | \
    sudo tee /etc/apt/apt-security-mirrors.txt >/dev/null
  task_sources+=(/etc/apt/apt-security-mirrors.txt)
fi

if ((${#task_sources[@]} == 0)) || \
    ! grep -Fq 'https://archive.ubuntu.com/ubuntu' "${task_sources[@]}"; then
  echo 'Ubuntu archive configuration was not found; review the runner image.' >&2
  exit 1
fi
if grep -Fq 'azure.archive.ubuntu.com' "${task_sources[@]}"; then
  echo 'The slow Ubuntu Azure mirror is still configured.' >&2
  exit 1
fi
printf '%s\n' 'Ubuntu packages: standard archive and security mirrors; original signing keys retained.'

# Playwright invokes apt itself. Bound idle transfers without changing its
# package list; the workflow step also has an overall time limit.
sudo tee /etc/apt/apt.conf.d/99vrampage-downloads >/dev/null <<'APT'
Acquire::http::Timeout "30";
Acquire::https::Timeout "30";
Acquire::Retries "1";
APT

# Playwright runs apt-get through sudo. Restrict only this invocation to the
# hosted Noble image's existing signed Ubuntu source definition; leave the
# original third-party sources and keyrings untouched for later steps.
if (($# == 0)); then
  echo 'Pass the original Playwright install-deps command.' >&2
  exit 1
fi
task_ubuntu_sources=/etc/apt/sources.list.d/ubuntu.sources
task_apt_config=/etc/apt/apt.conf.d/99vrampage-browser-sources
if [[ ! -f "$task_ubuntu_sources" ]] || \
    ! grep -Eq '^Signed-By:[[:space:]]+/usr/share/keyrings/ubuntu-archive-keyring.gpg[[:space:]]*$' "$task_ubuntu_sources" || \
    [[ ! -r /usr/share/keyrings/ubuntu-archive-keyring.gpg ]]; then
  echo 'Expected signed Ubuntu deb822 sources were not found; review the runner image.' >&2
  exit 1
fi
if [[ -e "$task_apt_config" || -L "$task_apt_config" ]]; then
  echo 'Unexpected existing browser APT source override.' >&2
  exit 1
fi
task_apt_dir=$(sudo mktemp -d /etc/apt/vrampage-browser-sources.XXXXXXXX)
task_restore_apt_sources() {
  local task_status=$?
  trap - EXIT
  sudo rm -f -- "$task_apt_config" || task_status=1
  sudo rm -rf -- "$task_apt_dir" || task_status=1
  exit "$task_status"
}
trap task_restore_apt_sources EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
sudo chmod 0755 "$task_apt_dir"
sudo install -m 0644 "$task_ubuntu_sources" "$task_apt_dir/ubuntu.sources"
if [[ "${VRAMPAGE_APT_SECURITY_HOST:-0}" == 1 ]]; then
  sudo python3 scripts/split-browser-apt-security.py "$task_apt_dir/ubuntu.sources"
fi
sudo tee "$task_apt_config" >/dev/null <<APT
Dir::Etc::sourcelist "/dev/null";
Dir::Etc::sourceparts "$task_apt_dir";
APT::Update::Error-Mode "any";
// Browser installation does not consume translated package descriptions.
// Keep package indexes, Release signatures, and package authentication intact.
Acquire::Languages "none";
APT

printf '%s\n' 'Browser dependencies: using the original signed Ubuntu sources only.'
"$@"
