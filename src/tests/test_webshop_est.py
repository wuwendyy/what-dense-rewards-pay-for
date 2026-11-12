import numpy as np

from couplings.core import outcomes
from estimators import make_estimator
from fluxpo.types import Trajectory

TASK = "i need a men's shirt, classic fit, color: asphalt, size: x-large, price lower than 50.00 dollars"
RES = "'Back to Search' [SEP] 'Page 1 (Total results: 50)' [SEP] 'Next >' [SEP] 'B09P39QN2W' [SEP] 'Men Classic Fit Shirt' [SEP] '$16.99'"
ITEM = ("'Back to Search' [SEP] '< Prev' [SEP] 'color' [SEP] 'black' [SEP] 'asphalt' [SEP] 'size' [SEP] 'large' [SEP] "
        "'x-large' [SEP] 'Men Classic Fit Shirt' [SEP] 'Price: $16.99' [SEP] 'Rating: N.A.' [SEP] 'Description' [SEP] "
        "'Features' [SEP] 'Reviews' [SEP] 'Buy Now'")


def _t(obs, acts, ok=False):
    return Trajectory("g", "g#0", TASK, obs, acts, ok)


def test_w3_monotone_on_good_path():
    t = _t(["'Search'", RES, ITEM, ITEM, ITEM], ["search[men shirt]", "click[b09p39qn2w]", "click[asphalt]", "click[x-large]"])
    v = make_estimator("W3").phi(t).values
    assert v[0] == 0 and np.all(np.diff(v) > 0) and v[-1] > 0.9


def test_w3_state_based_back_to_results():
    t = _t(["'Search'", RES, ITEM, RES], ["search[x]", "click[b09p39qn2w]", "click[back to search]"])
    v = make_estimator("W3").phi(t).values
    assert v[3] == v[1]


def test_w2_certifies_full_options_only():
    t = _t(["'Search'", RES, ITEM, ITEM, ITEM], ["search[x]", "click[b09p39qn2w]", "click[asphalt]", "click[x-large]"])
    v = make_estimator("W2").phi(t).values
    assert v[-1] == 1.0 and v[-2] == 2 / 3


def test_graded_outcome():
    a, b = _t(["'Search'"], []), _t(["'Search'"], [])
    a.extras["outcome"] = 0.4
    assert list(outcomes([a, b])) == [0.4, 0.0]
