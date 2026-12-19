"""Make a rough English voice track, align each measured sentence and write a project."""
import json
import subprocess
import sys
from math import ceil
from pathlib import Path

movie = Path(sys.argv[1]).resolve()
folder = Path(sys.argv[2]).resolve()
folder.mkdir(parents=True,exist_ok=False)
plan = dict(size=[1280,720],fps=30,shots=[dict(src=str(movie),frames=180,gain=0)],audio=[],captions=[])
for i,(start,end,text) in enumerate([(2,82,"Matching waves add together."),
                                    (82,177,"Opposite waves cancel out.")]):
    (folder/"line.txt").write_text(text)
    name = f"voice{i}.wav"
    subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","flite=textfile=line.txt:voice=slt",
                    "-ar","48000",name],cwd=folder,check=True)
    length = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration",
                            "-of","csv=p=0",name],cwd=folder))
    n = ceil(length*30)
    if start+n>end:
        raise ValueError(f"Shorten line {i} or extend the picture")
    plan["audio"].append(dict(src=name,at=start))
    plan["captions"].append([start,min(end,start+n+5),text])
(folder/"project.json").write_text(json.dumps(plan,indent=2))
