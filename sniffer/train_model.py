import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.metrics import classification_report
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.multioutput import MultiOutputClassifier
from sklearn.preprocessing import LabelEncoder

df = pd.read_csv("captures/dataset.csv")

# Encode categorical features
le_topic = LabelEncoder()
le_payload = LabelEncoder()
le_device = LabelEncoder()
le_version = LabelEncoder()
le_broker = LabelEncoder()

df["topic_enc"] = le_topic.fit_transform(df["topic"])
df["payload_enc"] = le_payload.fit_transform(df["payload_type"])
df["device_enc"] = le_device.fit_transform(df["device"])
df["version_enc"] = le_version.fit_transform(df["device_version"])
df["broker_enc"] = le_broker.fit_transform(df["broker"])

feature_cols = [
    "topic_enc",
    "qos",
    "payload_enc",
    "payload_len",
    "payload_entropy",
    "topic_depth",
    "inter_arrival",
    "has_temperature",
    "has_power",
    "msg_type",
]
X = df[feature_cols]
y = df[["device_enc", "version_enc", "broker_enc"]]

rf = RandomForestClassifier(
    n_estimators=200,
    max_depth=10,
    min_samples_split=5,
    class_weight="balanced",
    random_state=42,
)
gb = GradientBoostingClassifier(random_state=42)

targets = {
    "device": y["device_enc"],
    "version": y["version_enc"],
    "broker": y["broker_enc"],
}

print("\n 5-Fold CV (F1 Macro)\n")
for name, target in targets.items():
    rf_scores = cross_val_score(rf, X, target, cv=5, scoring="f1_macro")
    gb_scores = cross_val_score(gb, X, target, cv=5, scoring="f1_macro")
    print(
        f"{name.upper()} RF mean={rf_scores.mean():.4f} std={rf_scores.std():.4f} | "
        f"GB mean={gb_scores.mean():.4f} std={gb_scores.std():.4f}"
    )

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y["device_enc"]
)

model = MultiOutputClassifier(rf)
model.fit(X_train, y_train)
y_pred = model.predict(X_test)

print("\n Device Report:\n")
print(
    classification_report(
        y_test["device_enc"],
        y_pred[:, 0],
        labels=list(range(len(le_device.classes_))),
        target_names=le_device.classes_,
        zero_division=0,
    )
)

print("\n Version Report:\n")
print(
    classification_report(
        y_test["version_enc"],
        y_pred[:, 1],
        labels=list(range(len(le_version.classes_))),
        target_names=le_version.classes_,
        zero_division=0,
    )
)

print("\n Broker Report:\n")
print(
    classification_report(
        y_test["broker_enc"],
        y_pred[:, 2],
        labels=list(range(len(le_broker.classes_))),
        target_names=le_broker.classes_,
        zero_division=0,
    )
)

