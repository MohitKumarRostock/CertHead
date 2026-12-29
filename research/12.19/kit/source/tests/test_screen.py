"""One-sided analytical screen, compared with exact small counts and the earlier optimizer."""
from collections import Counter
from itertools import combinations_with_replacement, product
from random import Random
import unittest

import certhead_review as review
from certhead_unified.screen import screen


def table(counts, r=0, q=2):
    return dict(name="trial", format="certhead.counts.review/1", counts=counts, allowance=r, responses=q)


class Screen(unittest.TestCase):
    def test_strict_boundary(self):
        for d, cap, n in [(342,342,1801),(343,342,1801),(949,949,5000),(950,949,5000)]:
            if n==1801:
                rows=[[1712-d,d-15,0,60,0],[0,15,29,0,0]]
            else:
                rows=[[4759-d,d-41,0,160,0],[0,41,81,0,0]]
            r=screen(table(rows))
            self.assertEqual((r["size_ceiling"],r["cases"],r["recorded_shared"]),(cap,n,d))
            self.assertEqual(r["status"],"family_excluded" if d>cap else "unresolved")
            self.assertIs(r["operating_permission"],False)
            self.assertNotIn("counts",r)

    def test_different_obstructions(self):
        x=table([[1370,327,0,60,0],[0,15,29,0,0]],1)
        s=screen(x)
        self.assertEqual(s["worst_shared"],343)
        self.assertEqual(s["masks"]["01"]["worst_gain"],27)
        self.assertIn("primary_saving",s["masks"]["01"]["reasons"])
        y=table([[1430,327,0,0,0],[0,15,29,0,0]])
        t=screen(y)
        self.assertEqual(t["masks"]["01"]["reasons"],["alternative_saving"])
        self.assertEqual(t["status"],"family_excluded")

    def test_equality_fails(self):
        r=screen(table([[144,0,0,20,0],[0,0,9,0,0]],3))
        self.assertEqual(r["status"],"family_excluded")
        self.assertEqual((r["masks"]["01"]["worst_gain"],r["masks"]["01"]["minimum_gain"]),(3,4))

    def test_validation(self):
        for x in (None,{},table([[True,0,0,0,0],[0,0,0,0,0]]),
                  table([[0,0,0,0,1],[0,0,0,0,0]]),table([[5000,0,0,0,0],[1,0,0,0,0]])):
            self.assertRaises(ValueError,screen,x)

    def test_adverse_counts_by_enumeration(self):
        # One representative per column gives (reference, primary, alternative).
        examples=[(0,0,0),(1,0,0),(1,0,1),(0,0,1),(2,0,1)]
        checked=0
        for q in (2,3):
            alphabet=list(product(range(2),range(4 if q==2 else 5)))
            for n in (1,2,3):
                for cells in combinations_with_replacement(alphabet,n):
                    counts=[[0]*5 for _ in range(2)]
                    for s,k in cells:
                        counts[s][k]+=1
                    cases=[(s,*examples[k]) for s,k in cells]
                    for r in range(n+1):
                        report=screen(table(counts,r,q))
                        feasible=[[(s,int(y!=p),int(y!=a)) for (s,_,p,a),y in zip(cases,ys)]
                                  for ys in product(range(q),repeat=n)
                                  if sum(y!=ref for (_,ref,_,_),y in zip(cases,ys))<=r]
                        self.assertEqual(report["worst_shared"],max(sum(p*a for s,p,a in xs) for xs in feasible))
                        for mask,test in report["masks"].items():
                            actual=min(sum(p-a for s,p,a in xs if mask[s]=="1") for xs in feasible)
                            self.assertEqual(test["worst_gain"],actual)
                    checked+=1
        self.assertEqual(checked,449)

    def test_comparison_with_finite_optimizer(self):
        rand=Random(1219)
        outcomes=Counter()
        for i in range(84):
            q=2+i%3
            n=rand.randrange(80,241)
            a,b,h=rand.randrange(17),rand.randrange(1,36),rand.randrange(45)
            k=rand.randrange(8) if q>2 else 0
            obj=table([[n,a,i%4,h,k],[i%6,i%5,b,i%3,k]],i%7,q)
            result=screen(obj)
            success=review.evaluate(obj)["family_support"]
            outcomes[result["status"],success]+=1
            if success:
                self.assertEqual(result["status"],"unresolved")
        self.assertEqual(outcomes,{("family_excluded",False):55,
                                   ("unresolved",True):23,("unresolved",False):6})


if __name__=="__main__":
    unittest.main()
