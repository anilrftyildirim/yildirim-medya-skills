"""Check basic repository invariants; not a full YAML/spec validator."""
from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]/'skills'
errors=[]
folders=[p for p in root.iterdir() if p.is_dir()]
if not folders: errors.append('No skills')
for folder in folders:
    path=folder/'SKILL.md'
    if not path.is_file(): errors.append(f'{folder.name}: missing SKILL.md'); continue
    parts=path.read_text(encoding='utf-8').split('---',2)
    if len(parts)!=3 or parts[0].strip(): errors.append(f'{folder.name}: missing frontmatter'); continue
    name=re.search(r'^name: (.+)$',parts[1],re.M)
    desc=re.search(r'^description: (.+)$',parts[1],re.M)
    if not name or name[1]!=folder.name or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',folder.name) or len(folder.name)>64: errors.append(f'{folder.name}: invalid name')
    if not desc or not 1<=len(desc[1].strip())<=1024: errors.append(f'{folder.name}: invalid description')
    if not parts[2].strip(): errors.append(f'{folder.name}: empty body')
print('\n'.join(errors) if errors else f'{len(folders)} skills passed basic checks')
raise SystemExit(bool(errors))
