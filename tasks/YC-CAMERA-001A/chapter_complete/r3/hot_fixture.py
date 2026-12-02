import sys
from pathlib import Path
from inventory import A,R
from stage_audio import publish
folder=Path(sys.argv[1]).resolve()
assert folder.parent==(R/'evidence').resolve() and folder.name.startswith('hotAudit-')
digest='588e4d2f0e3fc0a1a091113db1621d452e896eb8d4789509419f5936703b33c4'
publish(folder,'MUS_THEME_WANG',A/'music/MUS_THEME_WANG_draft.wav',digest)
(folder/'hot_audio/MUS_THEME_WANG.sha256').rename(folder/'pointer-fixture.txt')