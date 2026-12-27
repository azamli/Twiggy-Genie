from genie.graph import is_yes


def test_allergen_blocked(auth, dish, add):
    assert add(auth(allergens=["peanuts"]), dish(lambda d: "peanut" in d.allergens)).status_code == 400


def test_diet_blocked(auth, dish, add):
    assert add(auth(diet="veg"), dish(lambda d: d.veg_type == "nonveg")).status_code == 400


def test_closed_restaurant_blocked(auth, dish, add):
    closed = dish(is_open=False)
    if closed:  # is city mein koi band restaurant ho tabhi
        assert add(auth(), closed).status_code == 400


def test_only_clear_yes_counts():
    assert is_yes("Yes!") and is_yes("haan")
    assert not is_yes("yes but remove the paneer")
    assert not is_yes("no")
