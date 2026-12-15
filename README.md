# iOS Backup for Home Assistant

Experimental v0.1.0 integration for [iOS Backup](https://github.com/razeencheng/iosbackup) v1.6.0. Not yet tested on HAOS.

## Installation
Add this repository to HACS as a custom Integration repository, or copy `custom_components/iosbackup` into your HA configuration directory. Restart Home Assistant and add iOS Backup under Devices & services. Enter the server URL and credentials. Prefer HTTPS; HTTP Basic credentials are not encrypted over HTTP.

Read-only polling every 30 seconds. Supports server and device sensors, dynamic discovery and automatic recovery after connection loss. Management commands and dashboard are planned; see [ROADMAP.md](ROADMAP.md).
