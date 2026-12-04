import torch
from torch.utils.data import TensorDataset, DataLoader

features = torch.randn(100, 3)
labels = (features[:, 1] > 0).long()
labels=torch.cat([labels,torch.tensor([2])])
print(features)
print(labels)

dataset = TensorDataset(features, labels)
dataloader = DataLoader(dataset, batch_size=10,shuffle=True)

print(dataset[0])

print(dataset[0][0].shape)
print(dataset[0][1].shape)