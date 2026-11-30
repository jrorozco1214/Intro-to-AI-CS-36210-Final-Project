import numpy as np


class LogisticReg:
    def __init__(self, lr = 0.5, epochs = 1500, λ = 0.01):
        self.lr = lr
        self.epochs = epochs
        self.λ = λ
        self.weights = None
        self.bias = 0.0

    def sig(self, z):
        z = np.clip(z, -500, 500)
        return 1.0/(1.0 + np.exp(-z))
    
    def plug(self, x, y):
        n_samp, n_feat = x.shape
        self.weights = np.zeros(n_feat)
        self.bias = 0.0

        n_pos = np.sum(y==1)
        n_neg = np.sum(y==0)
        w_pos = n_samp/(2.0 * n_pos) if n_pos > 0 else 1.0
        w_neg = n_samp/(2.0 * n_neg) if n_neg > 0 else 1.0
        sample_weights = np.where(y==1, w_pos, w_neg)

        for _ in range(self.epochs):
            lin = np.dot(x, self.weights) + self.bias
            ŷ = self.sig(lin)
            error = (ŷ - y) * sample_weights

            dw = (1/n_samp) * np.dot(x.T, error) + (self.λ * self.weights)
            db = (1/n_samp) * np.sum(error)

            self.weights -= self.lr * dw
            self.bias -= self.lr * db

    def predict_p(self, x):
        lin = np.dot(x, self.weights) + self.bias
        return self.sig(lin)

    def predict(self,x):
        thres = 0.5
        return (self.predict_p(x) >= thres).astype(int)