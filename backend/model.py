# Runs the complete pipeline
import torch
import torch.nn as nn
from preprocess import features, dates

#The name is misleading, this is just the LSTM cell
class ConvLSTMCell(nn.Module):
    def __init__(self, input_channels, hidden_channels, kernel_size=3):
        super().__init__()

        self.hidden_channels = hidden_channels

        self.conv = nn.Conv2d(
            in_channels=input_channels + hidden_channels,
            out_channels=4 * hidden_channels,
            kernel_size=kernel_size,
            padding=kernel_size // 2
        )

    def forward(self, x, h, c):
        # Combine today's input with yesterday's hidden state
        combined = torch.cat([x, h], dim=1)

        # Calculate all four gates in one convolution
        gates = self.conv(combined)

        i, f, g, o = torch.chunk(gates, 4, dim=1)

        i = torch.sigmoid(i)  # Input gate
        f = torch.sigmoid(f)  # Forget gate
        g = torch.tanh(g)     # Candidate memory
        o = torch.sigmoid(o)  # Output gate

        # Update memory and hidden state
        c = f * c + i * g
        h = o * torch.tanh(c)

        return h, c

#Convolution is applied here
class ConvLSTM(nn.Module):
    def __init__(self, input_channels=5, hidden_channels=16):
        super().__init__()

        self.hidden_channels = hidden_channels

        self.cell = ConvLSTMCell(input_channels, hidden_channels)

        self.output = nn.Conv2d(hidden_channels, 1, kernel_size=1)

    def forward(self, x):
        # x: [batch, time, channels, height, width]
        batch, time, channels, height, width = x.shape

        # Initialise hidden state and memory
        h = x.new_zeros(batch, self.hidden_channels, height, width)
        c = x.new_zeros(batch, self.hidden_channels, height, width)

        # Process each day sequentially
        for t in range(time):
            h, c = self.cell(x[:, t], h, c)

        # Predict next day's NDVI
        prediction = self.output(h)

        return prediction

