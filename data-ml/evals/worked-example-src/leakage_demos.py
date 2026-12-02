"""Four measured demonstrations of silent data-science failures. Fixed seeds; standard sklearn/pandas."""
import math, numpy as np, pandas as pd, sklearn
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold, KFold, cross_val_score
from sklearn.pipeline import make_pipeline

print(f"numpy {np.__version__}  pandas {pd.__version__}  scikit-learn {sklearn.__version__}\n")

def summarize(xs): return f"mean {np.mean(xs):.2f}  sd {np.std(xs):.2f}  (min {min(xs):.2f}, max {max(xs):.2f})"

# 1. feature selection before the split, on data where features and labels are independent -------------------
print("1. selection before cross-validation, 100 rows x 5000 pure-noise features, labels independent of features")
wrong, right = [], []
for seed in range(20):
    rng = np.random.default_rng(seed)
    X, y = rng.normal(size=(100, 5000)), rng.integers(0, 2, size=100)
    Xs = SelectKBest(f_classif, k=20).fit_transform(X, y)                         # sees every label
    wrong.append(cross_val_score(LogisticRegression(max_iter=1000), Xs, y, cv=5).mean())
    pipe = make_pipeline(SelectKBest(f_classif, k=20), LogisticRegression(max_iter=1000))
    right.append(cross_val_score(pipe, X, y, cv=5).mean())                         # selection refit inside each training fold
print("   true accuracy is 0.50 by construction")
print("   selected on all data, then CV :", summarize(wrong))
print("   selection inside the pipeline :", summarize(right))

# 2. correlated rows split at random -------------------------------------------------------------------------
print("\n2. 200 users x 20 rows; each user has a fingerprint in the features; the label is random per user (no real signal)")
rng = np.random.default_rng(1)
users = np.repeat(np.arange(200), 20)
fingerprint = rng.normal(size=(200, 10))
X = fingerprint[users] + 0.3 * rng.normal(size=(4000, 10))
y = rng.integers(0, 2, size=200)[users]
rf = RandomForestClassifier(n_estimators=100, random_state=0, n_jobs=1)
row_split = cross_val_score(rf, X, y, cv=KFold(5, shuffle=True, random_state=0)).mean()
grp_split = cross_val_score(rf, X, y, cv=GroupKFold(5), groups=users).mean()
print(f"   random row split  : accuracy {row_split:.2f}   <- the model memorized users")
print(f"   split by user     : accuracy {grp_split:.2f}   <- what new users would get")

# 3. join fan-out ---------------------------------------------------------------------------------------------
print("\n3. a join that silently multiplies rows")
orders = pd.DataFrame({"order_id": [1, 2, 3], "customer_id": [10, 10, 20], "cents": [500, 700, 900]})
addresses = pd.DataFrame({"customer_id": [10, 10, 20], "city": ["Pune", "Raipur", "Delhi"]})     # customer 10 has two address rows
merged = orders.merge(addresses, on="customer_id")
print(f"   orders {len(orders)} rows, merged {len(merged)} rows, revenue before {orders.cents.sum()}, after {merged.cents.sum()}")
try:
    orders.merge(addresses, on="customer_id", validate="many_to_one")
except pd.errors.MergeError as e:
    print("   validate='many_to_one' raises:", str(e).splitlines()[0][:95])

# 4. a metric without n, an interval or a baseline -------------------------------------------------------------
print("\n4. '80% accuracy' on 100 test rows, 70% of which are the majority class")
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n)
    r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - r) / d, (c + r) / d
lo, hi = wilson(80, 100); print(f"   model 80/100: 95% interval [{lo:.2f}, {hi:.2f}]")
print(f"   majority-class baseline: 70/100 = 0.70, interval [{wilson(70,100)[0]:.2f}, {wilson(70,100)[1]:.2f}]  -> the intervals overlap")
Xr = np.random.default_rng(3).normal(size=(100, 3)); yr = (np.random.default_rng(4).random(100) < 0.7).astype(int)
print("   DummyClassifier(most_frequent) accuracy on a 70/30 sample:", round(DummyClassifier(strategy="most_frequent").fit(Xr, yr).score(Xr, yr), 2))
