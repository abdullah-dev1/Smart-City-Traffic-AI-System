# ANN.py
# ANN-based Priority Prediction Module
# Includes:
# 1. Binary Classifier
# 2. Multi-class Neural Network


import math
import random

from data.training_data import (

    TRAINING_SAMPLES,
    VEHICLE_TYPE_ENCODING,
    SEVERITY_ENCODING,
    TIME_SENSITIVITY_ENCODING,
    TRAFFIC_DENSITY_ENCODING,
    PRIORITY_CLAIM_ENCODING,
    PRIORITY_LABELS,
    BINARY_LABELS

)


# ---------------- Activation Functions ---------------- #

def sigmoid(x):
   
    x = max(-500.0, min(500.0, x))  # prevent overflow
    return 1.0 / (1.0 + math.exp(-x))


def sigmoid_derivative(s):
    return s * (1.0 - s)


def relu(x):
    return max(0.0, x)


def relu_derivative(x):
    if x > 0:
        return 1.0
    return 0.0


def softmax(values):
    max_val = max(values)
    exp_values = [math.exp(v - max_val) for v in values]
    total = sum(exp_values)
    return [val / total for val in exp_values]


# ---------------- Utility Functions ---------------- #

def dot_product(weights, values):
    return sum(w * x for w, x in zip(weights, values))


def normalize(features):
    maxima = [3.0, 4.0, 4.0, 4.0, 5.0, 1.0]
    normalized = []

    for value, max_value in zip(features, maxima):
        if max_value == 0:
            normalized.append(0.0)
        else:
            normalized.append(value / max_value)

    return normalized


# ---------------- Binary Classifier ---------------- #

class BinaryClassifier:
    INPUT_SIZE = 6

    def __init__(self, lr=0.5, epochs=2000):
        random.seed(42)

        self.lr = lr
        self.epochs = epochs
        self.trained = False

        self.weights = [
            random.uniform(-0.5, 0.5)
            for _ in range(self.INPUT_SIZE)
        ]

        self.bias = random.uniform(-0.5, 0.5)

    def train(self, samples=None):
        if samples is None:
            samples = TRAINING_SAMPLES

        for _ in range(self.epochs):
            for features, binary_label, _ in samples:
                x = normalize(features)

                output = sigmoid(dot_product(self.weights, x) + self.bias)
                error = output - binary_label
                gradient = error * sigmoid_derivative(output)

                for i in range(self.INPUT_SIZE):
                    self.weights[i] -= self.lr * gradient * x[i]

                self.bias -= self.lr * gradient

        self.trained = True

    def predict(self, features):
        if not self.trained:
            self.train()

        x = normalize(features)
        score = sigmoid(dot_product(self.weights, x) + self.bias)

        label_index = 1 if score >= 0.5 else 0

        return {
            "label": BINARY_LABELS[label_index],
            "label_index": label_index,
            "confidence": round(score if label_index == 1 else 1 - score, 4),
            "raw_score": round(score, 4)
        }


# ---------------- Multi-class Neural Network ---------------- #

class MulticlassMLP:
    INPUT_SIZE = 6
    HIDDEN_1 = 8
    HIDDEN_2 = 6
    OUTPUT_SIZE = 4

    def __init__(self, lr=0.1, epochs=3000):
        random.seed(7)

        self.lr = lr
        self.epochs = epochs
        self.trained = False

        self.w1 = [
            [random.uniform(-0.5, 0.5) for _ in range(self.INPUT_SIZE)]
            for _ in range(self.HIDDEN_1)
        ]
        self.b1 = [random.uniform(-0.1, 0.1) for _ in range(self.HIDDEN_1)]

        self.w2 = [
            [random.uniform(-0.5, 0.5) for _ in range(self.HIDDEN_1)]
            for _ in range(self.HIDDEN_2)
        ]
        self.b2 = [random.uniform(-0.1, 0.1) for _ in range(self.HIDDEN_2)]

        self.w3 = [
            [random.uniform(-0.5, 0.5) for _ in range(self.HIDDEN_2)]
            for _ in range(self.OUTPUT_SIZE)
        ]
        self.b3 = [random.uniform(-0.1, 0.1) for _ in range(self.OUTPUT_SIZE)]

    def forward(self, x):
        hidden1_pre = [
            dot_product(self.w1[j], x) + self.b1[j]
            for j in range(self.HIDDEN_1)
        ]
        hidden1 = [relu(v) for v in hidden1_pre]

        hidden2_pre = [
            dot_product(self.w2[j], hidden1) + self.b2[j]
            for j in range(self.HIDDEN_2)
        ]
        hidden2 = [relu(v) for v in hidden2_pre]

        output_pre = [
            dot_product(self.w3[k], hidden2) + self.b3[k]
            for k in range(self.OUTPUT_SIZE)
        ]

        output = softmax(output_pre)

        return hidden1_pre, hidden1, hidden2_pre, hidden2, output_pre, output

    def train(self, samples=None):
        if samples is None:
            samples = TRAINING_SAMPLES

        for _ in range(self.epochs):
            for features, _, multiclass_label in samples:
                x = normalize(features)

                target = [
                    1.0 if i == multiclass_label else 0.0
                    for i in range(self.OUTPUT_SIZE)
                ]

                h1_pre, h1, h2_pre, h2, out_pre, output = self.forward(x)

                delta3 = [
                    output[k] - target[k]
                    for k in range(self.OUTPUT_SIZE)
                ]

                delta2 = []
                for j in range(self.HIDDEN_2):
                    error = sum(
                        delta3[k] * self.w3[k][j]
                        for k in range(self.OUTPUT_SIZE)
                    )
                    delta2.append(error * relu_derivative(h2_pre[j]))

                delta1 = []
                for j in range(self.HIDDEN_1):
                    error = sum(
                        delta2[m] * self.w2[m][j]
                        for m in range(self.HIDDEN_2)
                    )
                    delta1.append(error * relu_derivative(h1_pre[j]))

                for k in range(self.OUTPUT_SIZE):
                    for j in range(self.HIDDEN_2):
                        self.w3[k][j] -= self.lr * delta3[k] * h2[j]
                    self.b3[k] -= self.lr * delta3[k]

                for m in range(self.HIDDEN_2):
                    for j in range(self.HIDDEN_1):
                        self.w2[m][j] -= self.lr * delta2[m] * h1[j]
                    self.b2[m] -= self.lr * delta2[m]

                for j in range(self.HIDDEN_1):
                    for i in range(self.INPUT_SIZE):
                        self.w1[j][i] -= self.lr * delta1[j] * x[i]
                    self.b1[j] -= self.lr * delta1[j]

        self.trained = True

    def predict(self, features):
        if not self.trained:
            self.train()

        x = normalize(features)
        *_, output = self.forward(x)

        best_index = output.index(max(output))

        probabilities = {}
        for i in range(self.OUTPUT_SIZE):
            probabilities[PRIORITY_LABELS[i]] = round(output[i], 4)

        return {
            "label": PRIORITY_LABELS[best_index],
            "label_index": best_index,
            "confidence": round(output[best_index], 4),
            "probabilities": probabilities
        }


# ---------------- Main ANN Module ---------------- #

class ANNModule:

    def __init__(self):
        print("[ANN] Initialising classifiers...")

        self.binary = BinaryClassifier(lr=0.5, epochs=2000)
        self.mlp = MulticlassMLP(lr=0.1, epochs=3000)

        self.binary.train()
        self.mlp.train()

        print("[ANN] Training complete.")

    def build_features(self, request):
        vehicle = VEHICLE_TYPE_ENCODING.get(
            request.get("vehicle_type", "Civilian"), 1
        )

        severity = SEVERITY_ENCODING.get(
            request.get("incident_severity", "Low"), 1
        )

        time_sensitive = TIME_SENSITIVITY_ENCODING.get(
            request.get("time_sensitivity", False), 0
        )

        traffic = TRAFFIC_DENSITY_ENCODING.get(
            request.get("traffic_density", "Low"), 1
        )

        claim = PRIORITY_CLAIM_ENCODING.get(
            request.get("priority_claim", "Normal"), 0
        )

        distance = 3

        return [vehicle, severity, time_sensitive, traffic, distance, claim]

    def predict(self, request):
        features = self.build_features(request)

        binary_result = self.binary.predict(features)
        multiclass_result = self.mlp.predict(features)

        summary = (
            f"Priority: {multiclass_result['label']} | "
            f"{binary_result['label']} "
            f"(confidence: {multiclass_result['confidence']:.0%})"
        )

        return {
            "binary": binary_result,
            "multiclass": multiclass_result,
            "features_used": features,
            "summary": summary,
            "ann_priority": multiclass_result["label"],
            "ann_probabilities": multiclass_result["probabilities"]
        }

    def display_result(self, result):
        print("\n" + "=" * 50)
        print("ANN PRIORITY MODULE - RESULTS")
        print("=" * 50)

        binary = result["binary"]
        multiclass = result["multiclass"]

        print(
            f"Binary classifier : {binary['label']} "
            f"(score: {binary['raw_score']:.4f})"
        )

        print(
            f"Priority level    : {multiclass['label']} "
            f"(confidence: {multiclass['confidence']:.2%})"
        )

        print("\nClass probabilities:")

        for index, (label, probability) in enumerate(
            multiclass["probabilities"].items(), start=1
        ):
            print(f"  {index}. {label:<10} -> {probability * 100:.2f}%")

        print(f"\nSummary : {result['summary']}")
        print("-" * 50)