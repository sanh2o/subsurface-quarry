# SubsurfaceQuarry — Mining Your Own City's Bedrock

First-principles engineering, geology, and earth-moving observatory testing a 2040–2060 hypothesis: **India's 10–20× concrete and urban-excavation boom**, comparing surface quarrying, autonomous TBM tunneling, spoil transport, and 10-city bedrock geology.

- **Live interactive observatory:** https://sanh2o.github.io/subsurface-quarry/
- **3D studio assets:** Rendered cutaway and quarry vs. cavern visuals live in `web/assets/renders/` (local Blender scripts excluded).
- **Paper:** [`paper/`](paper/)

## Caveats & Limits

- First-principles parametric model using published rock, haulage, energy, and TBM literature ranges — not a site-specific geotechnical borehole design.

## Run Tests Locally

```bash
pytest -q engine/test_subsurface_model.py
```

## License

MIT License — see [`LICENSE`](LICENSE).
