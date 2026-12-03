import json
import os


class HighScoreManager:
    def __init__(self, path):
        self.path = path
        self.best_score = 0
        self.best_stage = 1
        self.load()

    def load(self):
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            self.best_score = max(0, int(data.get("best_score", 0)))
            self.best_stage = max(1, int(data.get("best_stage", 1)))
        except (OSError, ValueError, TypeError, AttributeError):
            self.best_score = 0
            self.best_stage = 1

    def save(self):
        data = {"best_score": self.best_score, "best_stage": self.best_stage}
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp_path = self.path.with_suffix(".tmp")
            tmp_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
            os.replace(tmp_path, self.path)
        except OSError:
            pass

    def submit(self, score, stage):
        new_record = score > self.best_score
        changed = False
        if new_record:
            self.best_score = score
            changed = True
        if stage > self.best_stage:
            self.best_stage = stage
            changed = True
        if changed:
            self.save()
        return new_record
