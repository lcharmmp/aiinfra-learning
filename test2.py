import torch

labels = torch.randint(0, 2, (10,))
print(labels)
labelsq = torch.randint(0, 2, (10,1))
print(labelsq)