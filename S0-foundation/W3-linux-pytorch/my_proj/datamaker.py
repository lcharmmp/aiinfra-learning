import torch
from torch import Tensor


def make_classification(
        n_samples: int = 256,
        noise: float = 0.2,
        seed: int = 0,
) -> tuple[Tensor, Tensor]:

    generator = torch.Generator().manual_seed(seed)
    labels = torch.randint(0, 2, (n_samples,), generator=generator)
    features = torch.randn(n_samples, 3, generator=generator)
    features[:,1] = 0.3*labels[:]-noise+2*noise*torch.rand(n_samples, generator=generator)
    features[:,2] = -0.3*labels[:]-noise+2*noise*torch.rand(n_samples, generator=generator)
    return features, labels

if __name__ == "__main__":
    features, labels = make_classification()
    for feature, label in zip(features, labels):
        print(feature[1].item(), label.item())