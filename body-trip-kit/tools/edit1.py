def ed(fn, *R):
    s = open(fn).read()
    for a, b in R:
        assert s.count(a) >= 1, (fn, a)
        s = s.replace(a, b)
    open(fn, 'w').write(s)


