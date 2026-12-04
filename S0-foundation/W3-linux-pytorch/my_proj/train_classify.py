from __future__ import print_function
import torch
from sympy.combinatorics import Subset
from torch import nn
from torch.utils.data import Dataset, DataLoader,TensorDataset,Subset
from datamaker import make_classification
import matplotlib.pyplot as plt

history = {'loss': [], 'train_acc': [],
            'val_acc':   []}
EPOCH = 200
def make_loader(
        n_samples: int = 256,
        batch_size: int = 16,
        train_ratio: float = 0.8,
        seed: int = 42,
) -> tuple[DataLoader, DataLoader]:
    features, labels = make_classification(n_samples=n_samples, noise=0.3,seed=seed)
    dataset = TensorDataset(features, labels)

    n_train = int(len(dataset) * train_ratio)
    train_index = range(n_train)
    val_index = range(n_train, len(dataset))
    train_dataset = Subset(dataset, train_index)
    val_dataset = Subset(dataset, val_index)

    train_loader = DataLoader(train_dataset, batch_size=batch_size,shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size,shuffle=True)
    return train_loader, val_loader

def train_one_epoch(
        model: nn.Module,
        loader: DataLoader,
        loss_fn: nn.Module,
        optimizer: torch.optim.Optimizer,
) -> float:
    model.train()
    total_loss = 0
    total_samples = 0
    for features, labels in loader:
        optimizer.zero_grad()
        logits = model(features)
        loss = loss_fn(logits, labels)
        loss.backward()
        optimizer.step()
        total_loss += loss.item()
        total_samples += labels.size(0)

    return total_loss / total_samples

@torch.no_grad()
def evaluate(
        model: nn.Module,
        loader: DataLoader,
) -> float:
    model.eval()

    correct = 0
    total = 0
    for features, labels in loader:
        logits = model(features)
        predictions = logits.argmax(dim=1)
        correct += predictions.eq(labels).sum().item()
        total += labels.size(0)

    return correct / total

def main():
    torch.manual_seed(0)

    train_loader,val_loader = make_loader()
    model = nn.Linear(3, 2)
    loss_fn = nn.CrossEntropyLoss()
    optimizer = torch.optim.SGD(model.parameters(), lr=0.05)
    for epoch in range(EPOCH):
        loss = train_one_epoch(model, train_loader, loss_fn, optimizer)
        vacc = evaluate(model, val_loader)
        tacc = evaluate(model, train_loader)
        print(f'Epoch {epoch}, Loss {loss},trainAccuracy {tacc}, valAccuracy {vacc}')
        history['loss'].append(loss)
        history['train_acc'].append(tacc)
        history['val_acc'].append(vacc)
        if epoch % 10 == 0:
            print(model.weight)  # 2×2 矩阵
            print(model.bias)  # 长度 2 向量
    torch.save(model.state_dict(),'model.pt')
    print('model saved')
    epochs = range(1,EPOCH+1)
    fig,ax1 = plt.subplots()
    ax1.plot(epochs,history['loss'],label='loss',color='red')
    ax2 = ax1.twinx()
    ax2.plot(epochs,history['train_acc'],label='train_acc')
    ax2.plot(epochs,history['val_acc'],label='val_acc')
    lines = ax1.get_lines() + ax2.get_lines()
    labels = [line.get_label() for line in lines]
    ax1.legend(lines, labels, loc='center right', framealpha=0.9)
    plt.show()

if __name__ == '__main__':
    main()