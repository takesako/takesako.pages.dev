from pathlib import Path
import json
import yaml
p = Path(__file__).resolve().parent
data = yaml.safe_load((p / "portfolio.yaml").read_text(encoding="utf-8"))
(p / "portfolio.json").write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
