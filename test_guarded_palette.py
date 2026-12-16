import itertools
import random
import unittest
from guarded_palette import construct, verify, Certificate


class ColorTests(unittest.TestCase):
    def test_exhaustive(self):
        checked = 0
        # Four right vertices, each with at most two left neighbors.
        groups = [0, 1, 2]
        opts = [tuple(i for i in range(3) if mask >> i & 1) for mask in range(7)]
        for rows in itertools.product(opts, repeat=4):
            result = construct(groups, rows, 2)
            # If chosen representatives happen to have a common neighbor,
            # the produced left-side colors can block a two-color solution.
            if result is not None:
                a, b, p = result
                self.assertTrue(verify(groups, rows, 2, result))
                for j, row in enumerate(rows):
                    for i in row:
                        self.assertNotEqual(a[i], b[j])
                for c, i in enumerate(p):
                    self.assertEqual({b[j] for j, row in enumerate(rows) if i in row}, {1-c})
                checked += 1
        self.assertGreater(checked, 100)

    def test_grouped(self):
        rng = random.Random(19)
        for k in range(3, 12):
            for _ in range(30):
                groups = [i // 3 for i in range(3 * k)]
                rows = [(3*i, 3*i+1, 3*i+1, 3*i+2) for i in range(k) for _ in range(k-1)]
                for _ in range(30):
                    rows.append(tuple(rng.sample(range(3*k), rng.randrange(k))))
                rng.shuffle(rows)
                cert = construct(iter(groups), map(iter, rows), k)
                self.assertTrue(verify(groups, rows, k, cert))

    def test_one_neighbor_per_color(self):
        g = ['a', 'b', 'c', 'd']
        rows = [[0],[0],[1],[1],[2],[2],[],[2,3]]
        cert = construct(g, rows, 3)
        self.assertTrue(verify(g, rows, 3, cert))
        self.assertFalse(verify(g, rows, 3, Certificate(cert.left, (1,) * 8, cert.representatives)))
        self.assertFalse(verify(g, rows, 3, Certificate(cert.left, cert.right, (0,1,3))))
        self.assertFalse(verify(g, rows, 3, None))
        self.assertIsNone(construct(g, rows + [[0, 1, 2]], 3))

    def test_insufficient(self):
        self.assertIsNone(construct([0,0], [[0],[1]], 2))
        self.assertIsNone(construct([], [], 3))
        self.assertIsNone(construct(range(3), [[0,1], [1,2]], 3))

    def test_invalid(self):
        for bad_k in [1, True, -1, 3.0]:
            with self.assertRaises(ValueError):
                construct([], [], bad_k)
        for i in [-1, 2, False, 1.0]:
            with self.assertRaises(ValueError):
                construct([0, 1], [[i]], 2)
        with self.assertRaises(TypeError):
            construct([[1]], [], 2)


if __name__ == '__main__':
    unittest.main()
