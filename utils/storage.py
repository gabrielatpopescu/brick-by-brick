import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


class StorageManager:
    # initialize the storage manager with a file path
    def __init__(self, filepath=None):
        if filepath is None:
            filepath = Path(__file__).resolve().parent.parent / "highscores.json"
        self.filepath = Path(filepath)

    # load the high score from the JSON file
    # convert the JSON data to a Python dictionary
    def load_high_score(self):
        try:
            data = json.loads(self.filepath.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return 0

        if isinstance(data, dict):
            score = data.get("high_score")
            if type(score) is int and score >= 0:
                return score
        return 0

    # save the high score to the JSON file
    def save_high_score(self, score):
        score = max(score, self.load_high_score())
        temp_path = None
        try:
            # replace the whole file once JSON has been written
            with NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=self.filepath.parent, delete=False
            ) as temp_file:
                temp_path = Path(temp_file.name)
                json.dump({"high_score": score}, temp_file)
                temp_file.write("\n")
            os.replace(temp_path, self.filepath)
        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)
        return score
