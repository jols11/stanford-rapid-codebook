import sqlite3
import unittest
from unittest.mock import patch
from threading import RLock

import numpy as np
import pandas as pd
from ai import embeddings as e
from benchmarks.evaluate import metrics
from database import queries


class Fake:
    def encode(self, texts, **kwargs):
        return np.array([[1,0] if s in ('bus','ride') else [0,1] for s in texts],dtype='f')


class Search(unittest.TestCase):
    def setUp(self):
        self.frame = pd.DataFrame({'Question':['tree','ride','bus',None]},index=[4,4,7,8])
        stub = patch.object(e,'_model',return_value=(Fake(),RLock()))
        stub.start()
        self.addCleanup(stub.stop)
        self.addCleanup(e._index.clear)

    def test_blank(self):
        self.assertTrue(e.search_semantic(' ',self.frame).empty)

    def test_empty(self):
        self.assertTrue(e.search_semantic('ride',pd.DataFrame()).empty)

    def test_column(self):
        with self.assertRaises(ValueError):
            e.search_semantic('bus',self.frame,'unknown')

    def test_ties(self):
        result = e.search_semantic('ride',self.frame,top_n=2)
        self.assertEqual(set(result.Question),{'bus','ride'})
        self.assertEqual(result.index.tolist(),[4,7])

    def test_filter(self):
        self.assertEqual(e.search_semantic('bus',self.frame.iloc[:2]).Question.iloc[0],'ride')

    def test_related(self):
        self.assertEqual(e.get_related_questions('bus',self.frame).Question.iloc[0],'ride')

    def test_missing(self):
        self.assertEqual(len(e.search_semantic('bus',self.frame)),4)
        self.assertTrue(pd.isna(self.frame.Question.iloc[-1]))

    def test_invalidation(self):
        old = e.get_dataset_embeddings(['bus','tree'])
        self.assertIs(old,e.get_dataset_embeddings(['bus','tree']))
        self.assertFalse(old.flags.writeable)
        np.testing.assert_equal(old[::-1],e.get_dataset_embeddings(['tree','bus']))
        with patch.object(e,'REVISION','new'):
            self.assertIsNot(old,e.get_dataset_embeddings(['bus','tree']))

    def test_alignment(self):
        with self.assertRaises(ValueError):
            e.rank(self.frame,np.ones((2,2)),np.ones((1,2)),1)

    def test_metrics(self):
        self.assertEqual(metrics([[0,1]],[{1,2}]),dict(hit5=1,mrr5=.5,recall5=.5))

    def test_sql(self):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.row_factory = sqlite3.Row
        db.execute('create table questions(variable_name,question_text,notes,module,survey_type)')
        db.execute("insert into questions values ('demo','fiction','','a','Childcare')")
        plan = db.execute("explain query plan select * from questions where module=? and question_text like ?",('a','%fiction%')).fetchone()
        self.assertIn('SCAN',plan[-1])
        with patch.object(queries,'get_connection',return_value=db):
            self.assertEqual(len(queries.search_questions('fiction',module='a')),1)
