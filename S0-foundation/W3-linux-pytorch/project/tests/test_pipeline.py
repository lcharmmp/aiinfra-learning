"""
W3 数据管线/训练循环的测试。

运行方式（在 project/ 目录下）：

    python3 -m unittest discover -s tests -v

这些测试需要先安装 CPU 版 PyTorch。
"""

import unittest

import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from toy_data import make_classification
from train_tiny import evaluate, make_loaders, train_one_epoch


class TestToyData(unittest.TestCase):
    def test_shapes_and_dtypes(self):
        features, labels = make_classification(n_samples=32, seed=0)
        self.assertEqual(tuple(features.shape), (32, 2))
        self.assertEqual(tuple(labels.shape), (32,))
        self.assertEqual(features.dtype, torch.float32)
        self.assertEqual(labels.dtype, torch.int64)

    def test_reproducible_with_seed(self):
        f1, l1 = make_classification(n_samples=16, seed=42)
        f2, l2 = make_classification(n_samples=16, seed=42)
        self.assertTrue(torch.equal(f1, f2))
        self.assertTrue(torch.equal(l1, l2))


class TestDataLoader(unittest.TestCase):
    def test_batch_shapes_and_count(self):
        features, labels = make_classification(n_samples=10, seed=1)
        dataset = TensorDataset(features, labels)
        loader = DataLoader(dataset, batch_size=4, shuffle=False)

        batches = list(loader)
        self.assertEqual(len(batches), 3)
        self.assertEqual(tuple(batches[0][0].shape), (4, 2))
        self.assertEqual(tuple(batches[-1][0].shape), (2, 2))


class TestAutograd(unittest.TestCase):
    def test_scalar_gradient(self):
        x = torch.tensor(2.0, requires_grad=True)
        y = x**2
        y.backward()
        self.assertAlmostEqual(x.grad.item(), 4.0)


class TestTrainingStep(unittest.TestCase):
    def test_one_step_changes_parameters(self):
        torch.manual_seed(0)
        features, labels = make_classification(n_samples=8, seed=0)
        model = nn.Linear(2, 2)
        loss_fn = nn.CrossEntropyLoss()
        optimizer = torch.optim.SGD(model.parameters(), lr=0.1)

        before = [param.detach().clone() for param in model.parameters()]

        optimizer.zero_grad()
        logits = model(features)
        loss = loss_fn(logits, labels)
        loss.backward()
        optimizer.step()

        changed = any(
            not torch.equal(before[index], param.detach())
            for index, param in enumerate(model.parameters())
        )
        self.assertTrue(changed)

    def test_train_one_epoch_returns_float(self):
        train_loader, val_loader = make_loaders(n_samples=32, batch_size=8, seed=0)
        model = nn.Linear(2, 2)
        loss_fn = nn.CrossEntropyLoss()
        optimizer = torch.optim.SGD(model.parameters(), lr=0.1)

        loss = train_one_epoch(model, train_loader, loss_fn, optimizer)
        accuracy = evaluate(model, val_loader)

        self.assertIsInstance(loss, float)
        self.assertGreaterEqual(loss, 0.0)
        self.assertGreaterEqual(accuracy, 0.0)
        self.assertLessEqual(accuracy, 1.0)


if __name__ == "__main__":
    unittest.main()
