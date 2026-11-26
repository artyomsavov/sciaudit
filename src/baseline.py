from .inference import model_step


def predict(item, paper, logs):
    return model_step("baseline", item, paper, paper["blocks"], logs)
