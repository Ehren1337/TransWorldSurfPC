# TransWorld Surf PC

This experimental Windows port uses the shared temp-recomp SDK and your original
TransWorld Surf USA retail Xbox disc image.

1. Place the ISO at `ISO/TransWorld Surf (USA).iso`.
2. Put the [temp-recomp SDK](https://github.com/Ehren1337/temp-recomp) beside this
   project and follow its Windows setup instructions.
3. From a Visual Studio Developer PowerShell opened in this project, run:

```powershell
py -3 ..\temp-recomp\scripts\build_game.py . --image "ISO\TransWorld Surf (USA).iso"
```

After the build, start `Play TransWorld Surf.bat` or
`Play TransWorld Surf 30 FPS.bat`. Both read the ISO directly.
