# Eufy RoboVac control for Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg?style=for-the-badge)](https://github.com/custom-components/hacs)
[![Release](https://img.shields.io/github/v/release/damacus/robovac?style=for-the-badge&color=18bcf2)](https://github.com/damacus/robovac/releases)
[![CI](https://img.shields.io/github/actions/workflow/status/damacus/robovac/ci.yml?branch=main&style=for-the-badge&label=CI)](https://github.com/damacus/robovac/actions/workflows/ci.yml)
[![Sponsor me on Github Sponsors](https://img.shields.io/badge/Sponsor-ea4aaa?style=for-the-badge&logo=github-sponsors&logoColor=%23EA4AAA&labelColor=white)](https://github.com/sponsors/damacus)

A Eufy RoboVac integration for Home Assistant. It talks to the vacuum over your local network, for start, stop, pause, return to base and locate, and shows battery level, cleaning status and errors.

📖 **[Full Documentation](https://damacus.github.io/robovac)** |
[Installation](https://damacus.github.io/robovac/installation/) |
[Configuration](https://damacus.github.io/robovac/configuration/) |
[Supported models](https://damacus.github.io/robovac/supported-models/) |
[Troubleshooting](https://damacus.github.io/robovac/troubleshooting/)

> [!IMPORTANT]
> **Version 2.0.0 requires you to remove and re-add the integration** when you upgrade from an older version.

## Installation

The steps below use [HACS](https://hacs.xyz). For a manual install, follow the [installation guide](https://damacus.github.io/robovac/installation/#manual-installation).

[![Open the repository in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=damacus&repository=robovac&category=integration)

1. Open the repository in HACS with the button above, or add `https://github.com/damacus/robovac` as a custom repository of the type "Integration".
2. Download it and restart Home Assistant.
3. Go to **Settings > Devices & Services > Add Integration** and search for "RoboVac".
4. Log in with your Eufy account. The integration reads the device ID, local key and model from it, and finds the IP address by itself.

See the [configuration guide](https://damacus.github.io/robovac/configuration/) for static IP setup.

## Supported models

| Series | Models |
| --- | --- |
| G | G10 Hybrid, G20, G20 Hybrid, G30 (also Edge, Verge, Hybrid), G32 Pro, G35, G35+, G40, G40+, G40 Hybrid, G40 Hybrid+, G50, G50 Hybrid |
| X | X8, X8 Hybrid, X8 Pro Hybrid, X8 Pro SES, X9 Pro, X10 Pro Omni |
| L | L35 Hybrid, L50 SES, L60, L60 Hybrid, L60 SES, L60 Hybrid SES, L70 Hybrid, LR20, LR30 Hybrid, LR30 Hybrid+ |
| Classic | 11S, 11S Plus, 15C, 15C Max, 25C, 25C Max, 30C, 30C Max, 35C |
| Others | S1 Pro, Omni C20 |

The [full table](https://damacus.github.io/robovac/supported-models/) has the model codes and protocol versions. To list the supported model codes from a checkout of this repository:

```bash
python -m custom_components.robovac.model_validator_cli --list
```

If yours is missing, a model from the same series may work. The guide for [adding a new vacuum](https://damacus.github.io/robovac/adding-new-vacuum/) shows how to add it properly.

## Map camera

X8 Pro class devices can show their floor plan as a camera entity, one color per room. It was tested on a T2276 and needs a Eufy cloud login, see [Map camera](docs/MAP_CAMERA.md).

## Debugging

See the [troubleshooting guide](https://damacus.github.io/robovac/troubleshooting/) for debugging instructions. If that doesn't help, open an [issue](https://github.com/damacus/robovac/issues) with your logs and configuration, without passwords and local keys.

## Development

See [DEVELOPMENT.md](DEVELOPMENT.md) for contribution guidelines and development setup.

## Credits

This project evolved from the original work by [Richard Mitchell](https://github.com/mitchellrj) and is based on the fork by [CodeFoodPixels](https://github.com/CodeFoodPixels). It also builds on work by [Andre Borie](https://gitlab.com/Rjevski/eufy-device-id-and-local-key-grabber) for obtaining local device IDs and keys.
