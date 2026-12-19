# Contributing

Reproduce a problem with the smallest possible synthetic clip. Include OS, Python and FFmpeg versions, the command, redacted project and expected frame or audio behavior. Do not attach private footage, model files, credentials, source paths or unredacted transcripts to public reports.

Keep source seconds separate from output frames. Frame ranges include the first frame and exclude the last. Preserve existing projects and avoid overwriting files. Document any new field, default, error case and host dependency. Test short, vertical and mixed-rate media as applicable.

Run `python -m unittest discover -s tests -v` in a clean environment before a pull request. For visual changes, render a representative shot, inspect its beginning, midpoint and end at full size, and compare an exported frame with the intended design. For audio changes check speech, loudness, peaks, silence and the final sample. State any checks that require optional tools.

Use only original or cleared contributions. Credit dependencies and external work. See the [MIT License](LICENSE) for the terms of this project.
