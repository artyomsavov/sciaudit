from .inference import model_step


def predict(item, paper, logs, backend=None):
    return model_step("baseline", item, paper, paper["blocks"], logs, backend=backend)
