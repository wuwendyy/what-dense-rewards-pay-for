"""WebShop progress instrument Phi_env (DECISIONS D5/D6-N4).

Phi_env(s) = the score WebShop's own reward function would give if the agent bought now:
  * start page                      -> 0
  * search-results page             -> max over the listed products of get_reward(p, goal, price, options={})
  * item page (asin, chosen options) -> get_reward(item, goal, price, options)
  * after purchase                  -> the final task score
It reads the hidden goal, so it is a *training-time instrument only* (like h* in ALFWorld);
planner-free estimators never see it.  It is a function of the page state, hence cycle-safe.
"""
from __future__ import annotations


def phi_env(text_env) -> float:
    from web_agent_site.engine.engine import get_product_per_page, get_top_n_product_from_keywords
    from web_agent_site.engine.goal import get_reward
    srv = text_env.server
    sess = srv.user_sessions.get(text_env.session)
    if sess is None:
        return 0.0
    if sess.get("done"):
        return float(sess.get("reward", 0.0))
    goal = sess["goal"]
    asin = sess.get("asin")
    if asin:
        prod = srv.product_item_dict[asin]
        r, _ = get_reward(prod, goal, price=srv.product_prices.get(asin), options=sess.get("options", {}),
                          verbose=True)
        return float(r)
    kw = sess.get("keywords")
    if not kw:
        return 0.0
    top = get_top_n_product_from_keywords(kw, srv.search_engine, srv.all_products, srv.product_item_dict)
    page = get_product_per_page(top, sess.get("page", 1))
    best = 0.0
    for p in page:
        a = p["asin"]
        r, _ = get_reward(srv.product_item_dict[a], goal, price=srv.product_prices.get(a), options={}, verbose=True)
        best = max(best, float(r))
    return best
