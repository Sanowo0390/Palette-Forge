# Palette Forge

Start with [DEVELOPMENT.md](DEVELOPMENT.md) for the current baseline, verification status and open work. Read the relevant implementation and recent commits before editing. The repository contains everything needed to resume development without a prior conversation.

## Working agreements

- Keep the offline app usable by opening `PaletteForge.html` directly. It is the source and the downloadable app. There is no separate build step.
- Keep the initial screen focused on choosing originals and palette sources. Keep advanced controls out of the default path. Update Japanese, English and Simplified Chinese together, including error messages.
- Preserve the distinction between app version and settings format. Retain compatibility with existing settings when changing the schema.
- Preserve original alpha, manual edits and unchecked files. Keep the preview and export on the same color path. Visual guides must never appear in saved images.
- Use generated test fixtures. Keep local files, credentials, resource packs, game assets, project settings and private discussion out of commits, issues and screenshots.
- Run `python -B test_preview.py`, `python -B test_workflow.py`, `python -B test_matching.py` and `python -B test_editor.py` from the repository root after relevant changes. Record any untested paths. Browser tests cannot confirm in-game rendering.
- Update the status and open work in `DEVELOPMENT.md` when behavior or verification changes. Update the user guide for visible changes. Document reproducible facts and explicit decisions. Keep suggestions separate from agreed work.

Publication, licensing and repository visibility are maintainer decisions. Do not infer a release or version bump from a maintenance change.
