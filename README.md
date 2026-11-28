# TransWorld Surf PC

This experimental Windows port uses the shared temp-recomp SDK and your original
TransWorld Surf USA retail Xbox disc image.

## Build and play

1. Put your USA retail `.iso` directly in `ISO/`. Any filename works.
2. Double-click **Build.bat**. The builder checks the required tools and asks for
   the ISO if it needs to extract the matching `default.xbe`.
3. Run **Play TransWorld Surf.bat** or **Play TransWorld Surf 30 FPS.bat**.
   Both load the ISO directly.

The launcher uses the pinned shared SDK under `vendor/temp-recomp`. It
also supports an adjacent shared `temp-recomp` checkout and a kit selected
through `TEMP_RECOMP_SDK`.

Run `Build.bat -CheckOnly -NoInstall` for a read-only requirements and
input check. Add `-Image "ISO\YourDisc.iso"` on a fresh
checkout, using your ISO filename.

## License

The [No-Sale License](LICENSE) allows you to use, fork, modify, and share
covered project code for free. Selling it or charging for access is prohibited.
The SDK and third-party components retain their own licenses.

See the [contribution policy](CONTRIBUTING.md) for outside pull requests.
