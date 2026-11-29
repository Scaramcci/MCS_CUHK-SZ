import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from protocol import allocation, parse_label


class ProtocolTest(unittest.TestCase):
    def test_budget_and_direction(self):
        result={m:allocation(m,28,9728,31488) for m in ['L-U','L-A','L-M','L-L','Q-U']}
        for a,b in result.values():
            self.assertEqual(sum(a)*9728+sum(b)*31488,9232384)
        self.assertGreater(sum(result['L-A'][0]),sum(result['L-U'][0]))
        self.assertGreater(sum(result['L-M'][1]),sum(result['L-U'][1]))
        self.assertGreater(min(result['L-L'][0][-10:]),max(result['L-L'][0][:-10]))
        self.assertEqual(result['L-U'],result['Q-U'])

    def test_scoring(self):
        for text in ['positive',' Positive. ','POSITIVE!']:self.assertEqual(parse_label(text),1)
        for text in ['negative',' negative.']:self.assertEqual(parse_label(text),0)
        for text in ['', 'not positive','positive negative','This is positive']:self.assertIsNone(parse_label(text))


if __name__=='__main__':unittest.main()
