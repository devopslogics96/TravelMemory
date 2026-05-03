# Travel Memory Deployment Diagram

This diagram describes the production architecture for Travel Memory with a separate frontend server and backend server.

```mermaid
flowchart TD
  A[Cloudflare] --> B[Frontend DNS]
  A --> C[Backend DNS]

  subgraph Frontend Flow
    B --> D[AWS ALB / Frontend Load Balancer]
    D --> E[Frontend EC2 Instance]
    E --> F[Nginx Static Server]
    F --> G[React Build `/home/ubuntu/TravelMemory/frontend/build`]
  end

  subgraph Backend Flow
    C --> H[Backend Load Balangraph TD
    %% Define Styles
    classDef cloud fill:#f9f,stroke:#333,stroke-width:1px,rx:10,ry:10;
    classDef aws fill:#FF9900,stroke:#333,stroke-width:1px,color:white,rx:5,ry:5;
    classDef db fill:#3F3F3F,stroke:#333,stroke-width:1px,color:white,rx:15,ry:15;
    classDef user fill:#fff,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5;

    %% User/Client
    EndUser[("🌍 End User<br/>(Web Browser)")This diagram illustrates the high-level deployment architecture for the Travel Memory MERN stack application, incorporating your requirements for EC2 hosting, scalability via load balancing, and a custom domain connected through Cloudflare.

### Deployment Flow Diagram
```mermaid
graph TD
    %% Nodes and Actors
    User([🌍 End User <br/> Web Browser])
    
    subgraph Cloudflare_DNS ["☁️ Cloudflare (DNS & SSL)"]
        direction TB
        CF_Proxy[Cloudflare Edge Proxy]
        CNAME[CNAME Record: 'app.custom.com']
        ARecord[A Record: 'static.custom.com']
    end

    subgraph AWS_Cloud ["☁️ Amazon Web Services (AWS)"]
        direction TB
        
        %% Entry Point
        ALB[⚖️ AWS Application Load Balancer]
        
        %% Scalable Fleet
        subgraph EC2_Fleet ["EC2 Instance Fleet (Scaling)"]
            direction LR
            
            subgraph EC2_1 ["📄 EC2 Instance 1"]
                Nginx1[Nginx Reverse Proxy <br/> (Port 80/443)]
                React1[Frontend: React App <br/> (Static Files / Port 80)]
                Node1[Backend: Node.js API <br/> (Port 3000)]
            end

            subgraph EC2_2 ["📄 EC2 Instance 2"]
                Nginx2[Nginx Reverse Proxy <br/> (Port 80/443)]
                React2[Frontend: React App <br/> (Static Files / Port 80)]
                Node2[Backend: Node.js API <br/> (Port 3000)]
            end
            
            subgraph EC2_N ["📄 EC2 Instance N..."]
                NginxN[Nginx Reverse Proxy <br/> (Port 80/443)]
                ReactN[Frontend: React App <br/> (Static Files / Port 80)]
                NodeN[Backend: Node.js API <br/> (Port 3000)]
            end
        end
    end

    subgraph Database_Layer ["🗄️ Database (External/Hosted)"]
        MongoDB[("MongoDB Atlas / Managed DB")]
    end

    %% --- Connections and Flow --- %%

    %% 1. User to DNS
    User -- "1. Requests 'app.custom.com'" --> Cloudflare_DNS
    CF_Proxy -- "Resolves CNAME to ALB" --> ALB

    %% 2. Load Balancing
    ALB -- "2. Distributes Traffic (Round Robin)" --> Nginx1
    ALB -- "Distributes Traffic" --> Nginx2
    ALB -- "Distributes Traffic" --> NginxN

    %% 3. Reverse Proxy Handling (Inside EC2)
    Nginx1 -- "Proxy /api to localhost:3000" --> Node1
    Nginx1 -- "Serves / (React) from Static Build" --> React1
    
    Nginx2 -- "Proxy /api to localhost:3000" --> Node2
    Nginx2 -- "Serves / (React) from Static Build" --> React2

    %% 4. Backend to Database
    Node1 -- "3. Reads/Writes (via Mongoose)" --> MongoDB
    Node2 -- "Reads/Writes (via Mongoose)" --> MongoDB
    NodeN -- "Reads/Writes (via Mongoose)" --> MongoDB

    %% 5. OPTIONAL: User direct to EC2 (A Record Route)
    User -.-> "A Record: 'static.custom.com'" -.-> NginxN

    %% --- Styling --- %%
    classDef cloud fill:#fdf,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5;
    classDef aws fill:#FF9900,stroke:#333,stroke-width:1px,color:white;
    classDef instance fill:#f9f,stroke:#333,stroke-width:1px;
    classDef db fill:#3F3F3F,stroke:#333,stroke-width:1px,color:white;
    classDef proxy fill:#666,stroke:#fff,stroke-width:1px,color:white;

    class AWS_Cloud,Cloudflare_DNS cloud;
    class ALB,EC2_1,EC2_2,EC2_N aws;
    class Node1,Node2,NodeN,React1,React2,ReactN instance;
    class MongoDB db;
    class Nginx1,Nginx2,NginxN proxy;cer / Backend DNS]
    H --> I[Backend EC2 Instance]
    I --> J[Nginx Reverse Proxy]
    J --> K[Node.js Backend `travelmemory-backend`]
    K --> L[MongoDB Cluster / Atlas]
  end

  E --> M[PM2 Process Manager]
  I --> M

  classDef cloud fill:#f8f9fa,stroke:#4b78b4,stroke-width:1px;
  classDef server fill:#e9f5ff,stroke:#1f4e79,stroke-width:1px;
  classDef db fill:#fff3cd,stroke:#d39e00,stroke-width:1px;
  class A,B,C,D,H cloud;
  class E,F,G,I,J,K,M server;
  class L db;
```

## Explanation

- Cloudflare handles DNS, SSL, and CDN/proxy traffic.
- Frontend traffic is directed to the frontend load balancer and served by an Ubuntu EC2 instance running nginx.
- Backend traffic is routed to the backend load balancer or backend DNS and served by a separate Ubuntu EC2 instance.
- The frontend server hosts the static React build.
- The backend server runs Node.js behind nginx and connects to MongoDB using the `MONGO_URI`.
- PM2 manages the Node.js process on the backend.
