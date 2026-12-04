from app.matching.union_find import UnionFind


def test_union_find_basic_grouping():
    uf = UnionFind([1, 2, 3, 4])
    uf.union(1, 2)
    uf.union(2, 3)

    assert uf.find(1) == uf.find(2) == uf.find(3)
    assert uf.find(4) != uf.find(1)

    groups = [sorted(g) for g in uf.groups()]
    assert sorted(groups) == [[1, 2, 3], [4]]


def test_union_find_idempotent():
    uf = UnionFind(["a", "b"])
    assert uf.union("a", "b") is True
    assert uf.union("a", "b") is False
    assert len(uf.groups()) == 1
