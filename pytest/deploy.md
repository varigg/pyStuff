graph LR;
    A[Users Edit Multiple Files] --> B(Pre-deployment Hook);
    B --> C[Combine Files into Config Map];
    C --> D[Deploy to Kubernetes Cluster];