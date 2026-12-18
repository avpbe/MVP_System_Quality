from sklearn.metrics import accuracy_score
from sklearn.metrics import f1_score


class Avaliador:

    def avaliar_acuracia(self, modelo, X, y):
        """ Faz a predição de X e retorna a acurácia em relação às classes reais y. """
        predicoes = modelo.predict(X)
        return accuracy_score(y, predicoes)

    def avaliar_f1_por_classe(self, modelo, X, y, classes):
        """ Retorna um dicionário com o F1-score de cada classe. """
        predicoes = modelo.predict(X)
        valores = f1_score(y, predicoes, labels=classes, average=None)
        return dict(zip(classes, valores))
