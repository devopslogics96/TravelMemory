# Travel Memory

## Project Overview

Travel Memory is a full-stack MERN application for storing and viewing travel experiences.
The backend is built with Node.js, Express, and MongoDB.
The frontend is a React application that talks to the backend via a REST API.

This repository contains:
- `backend/` — Node.js server and API routes
- `frontend/` — React client application

## Features

- Add new travel experiences
- View all trips
- View trip details by ID
- Frontend / backend integration via API

## Local Setup

### Backend

1. Change directory to the backend:
   ```bash
   cd backend
   ```
2. Install packages:
   ```bash
   npm install
   ```
3. Create a `.env` file in `backend/` with:
   ```env
   MONGO_URI='YOUR_MONGODB_CONNECTION_STRING'
   PORT=3001
   ```
   - If the database is already created in MongoDB, use the existing connection URI including database name, username, and password.
4. Start the backend server:
   ```bash
   node index.js
   ```

The backend exposes:
- `GET /hello`
- `GET /trip`
- `POST /trip`
- `GET /trip/:id`

### Frontend

1. Change directory to the frontend:
   ```bash
   cd frontend
   ```
2. Install packages:
   ```bash
   npm install
   ```
3. Create a `.env` file in `frontend/` with:
   ```env
   REACT_APP_BACKEND_URL=http://localhost:3001
   ```
4. Start the React app:
   ```bash
   npm start
   ```

## Frontend / Backend Connection

The frontend uses `frontend/src/url.js` to locate the API server.
By default it points to:
```js
export const baseUrl = process.env.REACT_APP_BACKEND_URL || "http://localhost:3001";
```

For deployment on EC2, update `REACT_APP_BACKEND_URL` to your backend endpoint or reverse proxy address.

## EC2 Ubuntu Deployment (DevOps)

The following steps describe a DevOps deployment for Ubuntu EC2 when the backend and frontend are hosted on separate servers.

### 1. Launch EC2 Instances

- Create one Ubuntu EC2 instance for the backend.
- Create a separate Ubuntu EC2 instance for the frontend.
- Configure Security Group rules for each instance:
  - `SSH` (port 22)
  - `HTTP` (port 80)
  - `HTTPS` (port 443)
  - `Custom TCP` port `3001` only for the backend instance if needed for internal access
- Attach key pairs and save the `.pem` files.

### 2. SSH into Each Instance

Backend:
```bash
ssh -i /path/to/backend-key.pem ubuntu@<BACKEND_EC2_PUBLIC_IP>
```

Frontend:
```bash
ssh -i /path/to/frontend-key.pem ubuntu@<FRONTEND_EC2_PUBLIC_IP>
```

### 3. Install System Packages on Both Servers

```bash
sudo apt update
sudo apt install -y nginx git curl
```

### 4. Install Node.js and npm on Both Servers

```bash
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install -y nodejs
node -v
npm -v
```

### 5. Install PM2 on Both Servers

```bash
sudo npm install -g pm2
pm2 -v
```

### 6. Clone the Repository on Each Server

```bash
cd /home/ubuntu
git clone https://github.com/UnpredictablePrashant/TravelMemory.git
cd TravelMemory
```

### 7. Configure the Backend Server

```bash
cd backend
npm install
```

Create `backend/.env`:

```env
MONGO_URI='YOUR_MONGODB_CONNECTION_STRING'
PORT=3001
```

Start backend with PM2:

```bash
pm2 start index.js --name travelmemory-backend
pm2 save
pm2 startup systemd
```

### 8. Configure the Frontend Server

```bash
cd frontend
npm install
```

Update or create `frontend/.env` on the frontend server with the backend host or ALB endpoint:

```env
REACT_APP_BACKEND_URL=http://<BACKEND_PUBLIC_IP_OR_LOAD_BALANCER>:3001
```

Build production files:

```bash
npm run build
```

### 9. Configure nginx on the Backend Server

On the backend server, nginx is only needed if you want to expose the backend through a reverse proxy.

Create a backend nginx config:

```bash
sudo rm /etc/nginx/sites-enabled/default
sudo nano /etc/nginx/sites-available/travelmemory-backend
```

Paste this config:

```nginx
server {
    listen 80;
    server_name backend.your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:3001;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

Enable and test nginx:

```bash
sudo ln -s /etc/nginx/sites-available/travelmemory-backend /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 10. Configure nginx on the Frontend Server

On the frontend server, nginx serves the React build files.

```bash
sudo rm /etc/nginx/sites-enabled/default
sudo nano /etc/nginx/sites-available/travelmemory-frontend
```

Paste this config:

```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;

    root /home/ubuntu/TravelMemory/frontend/build;
    index index.html;

    location / {
        try_files $uri /index.html;
    }
}
```

Enable and test nginx:

```bash
sudo ln -s /etc/nginx/sites-available/travelmemory-frontend /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 11. Set Backend URL in Frontend

Because frontend and backend are on different servers, the frontend should use the backend address:

```env
REACT_APP_BACKEND_URL=http://<BACKEND_PUBLIC_IP_OR_DNS>:3001
```

If you expose backend through nginx and Cloudflare, use the public backend domain.

### 12. Secure Both Servers with HTTPS (Optional)

Install Certbot on each server and obtain certificates for each domain:

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com -d www.your-domain.com
```

For the backend server use the backend subdomain:

```bash
sudo certbot --nginx -d backend.your-domain.com
```

### 13. Load Balancing and Auto Scaling

For production and high availability, implement load balancing and auto scaling to handle traffic spikes and ensure resilience.

#### Create Application Load Balancers (ALB)

1. **Frontend ALB**:
   - Go to AWS EC2 Console > Load Balancers > Create Load Balancer.
   - Choose "Application Load Balancer".
   - Name: `travelmemory-frontend-alb`
   - Scheme: Internet-facing
   - IP address type: IPv4
   - Listeners: Add HTTP (port 80)
   - Availability Zones: Select at least two subnets in different AZs.

2. **Backend ALB** (Optional, for API load balancing):
   - Similar to frontend, name: `travelmemory-backend-alb`
   - This can be internal if only accessed by frontend.

#### Create Target Groups

1. **Frontend Target Group**:
   - Go to EC2 Console > Target Groups > Create target group.
   - Target type: Instances
   - Name: `travelmemory-frontend-tg`
   - Protocol: HTTP, Port: 80
   - Network: Use the same network as your frontend instances
   - Health check path: `/` (or a static file)
   - Register your frontend EC2 instances.

2. **Backend Target Group**:
   - Name: `travelmemory-backend-tg`
   - Protocol: HTTP, Port: 80 (nginx proxy)
   - Health check path: `/hello`
   - Register backend EC2 instances.

#### Configure ALB Listeners and Rules

1. For Frontend ALB:
   - Default action: Forward to `travelmemory-frontend-tg`

2. For Backend ALB:
   - Default action: Forward to `travelmemory-backend-tg`

#### Set Up Auto Scaling Groups (ASG)

1. **Frontend ASG**:
   - Go to EC2 Console > Auto Scaling Groups > Create Auto Scaling group.
   - Name: `travelmemory-frontend-asg`
   - Launch template: Create one based on your frontend EC2 (AMI, instance type, key pair, security group).
   - Network: Same as the ALB
   - Load balancing: Attach to `travelmemory-frontend-alb`
   - Group size: Min 1, Desired 2, Max 5
   - Scaling policies: Target tracking (e.g., CPU utilization 70%)

2. **Backend ASG**:
   - Name: `travelmemory-backend-asg`
   - Launch template: Based on backend EC2.
   - Attach to `travelmemory-backend-alb`
   - Similar group size and policies.

#### Update DNS and Frontend Configuration

1. Update Cloudflare DNS:
   - Change A/CNAME records to point to ALB DNS names instead of EC2 IPs.

2. Update frontend `.env`:
   ```env
   REACT_APP_BACKEND_URL=http://<backend-alb-dns-name>
   ```

#### Monitoring and Scaling

- Use CloudWatch for metrics.
- Set up alarms for scaling (e.g., high CPU triggers scale out).
- Test by terminating instances and verifying ASG launches new ones.

#### Cost Considerations

- ALB costs ~$0.0225/hour + LCU charges.
- ASG helps optimize costs by scaling based on demand.
- Use Reserved Instances for baseline capacity.

### 14. Cloudflare Domain Setup

- Add your domain to Cloudflare.
- Set DNS records:
  - `A` record for `your-domain.com` -> frontend EC2 public IP or frontend ALB DNS name.
  - `CNAME` record for `www` -> your frontend load balancer DNS name.
  - `CNAME` or `A` record for `backend.your-domain.com` -> backend EC2 public IP or backend ALB.
- Enable proxy status for traffic and security.
- Use Cloudflare SSL mode set to "Full" or "Full (strict)".

## Automation Scripts

This repository includes automation scripts for managing AWS EC2 resources and network security using boto3. These scripts are located in the `automation/` directory and can be used to automate instance and security group operations.

See `automation/README.md` for detailed usage instructions.

Available scripts:
- Create, stop, and delete EC2 instances
- Create, update, and delete security groups
- List all instances and security groups

## Complete Setup Guide

This guide provides step-by-step instructions for setting up the Travel Memory application from local development to production deployment on AWS EC2.

### Prerequisites

- Node.js (v16 or higher)
- npm
- Git
- AWS Account with IAM permissions for EC2
- MongoDB database (Atlas or self-hosted)
- Custom domain (for production)
- Cloudflare account (for DNS and SSL)

### Step 1: Local Development Setup

#### Backend Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/UnpredictablePrashant/TravelMemory.git
   cd TravelMemory/backend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Create `.env` file:
   ```env
   MONGO_URI='mongodb://localhost:27017/travelmemory'  # Or your MongoDB URI
   PORT=3001
   ```

4. Start the backend:
   ```bash
   npm start
   ```
   The backend will run on `http://localhost:3001`.

#### Frontend Setup

1. Open a new terminal and navigate to frontend:
   ```bash
   cd ../frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Create `.env` file:
   ```env
   REACT_APP_BACKEND_URL=http://localhost:3001
   ```

4. Start the frontend:
   ```bash
   npm start
   ```
   The frontend will run on `http://localhost:3000`.

5. Test the application:
   - Open `http://localhost:3000` in your browser
   - Add a new trip via the frontend
   - Verify data appears in MongoDB

### Step 2: Prepare for Deployment

#### Configure AWS Credentials

1. Install AWS CLI:
   ```bash
   pip install awscli
   ```

2. Configure credentials:
   ```bash
   aws configure
   ```
   Enter your AWS Access Key ID, Secret Access Key, default region (e.g., us-east-1), and output format (json).

#### Set Up Network and Security

For deployment, configure your EC2 network security and firewall rules to allow web traffic and backend API access.

1. **Create Security Groups**:
   - Frontend SG: Allow HTTP/HTTPS from 0.0.0.0/0 and SSH from your IP.
   - Backend SG: Allow port 3001 from the frontend host or your trusted network, and SSH from your IP.

2. **Configure Routing or Firewall Rules**:
   - Ensure the backend server can reach MongoDB and the frontend can reach the backend.
   - Allow outbound access if your backend needs to connect to an external database service.

#### Create MongoDB Database

1. Sign up for MongoDB Atlas or set up a self-hosted MongoDB instance.
2. Create a database named `travelmemory`.
3. Get the connection string (e.g., `mongodb+srv://username:password@cluster.mongodb.net/travelmemory`).
4. Ensure Atlas IP whitelist allows your deployment network or EC2 security groups.

### Step 3: Deploy to AWS EC2

#### Use Automation Scripts for EC2 Management

Navigate to the automation directory:
```bash
cd automation
```

1. Create security groups:
   ```bash
   python create_security_group.py travelmemory-frontend "Frontend security group" <network_id>
   python create_security_group.py travelmemory-backend "Backend security group" <network_id>
   ```
   Replace `<network_id>` with your actual network identifier if required, and note the Group IDs returned.

2. Update security groups (add rules for SSH, HTTP, HTTPS, and backend port):
   ```bash
   python update_security_group.py sg-xxxxxxxx tcp 22 0.0.0.0/0  # SSH
   python update_security_group.py sg-xxxxxxxx tcp 80 0.0.0.0/0  # HTTP
   python update_security_group.py sg-xxxxxxxx tcp 443 0.0.0.0/0 # HTTPS
   python update_security_group.py sg-xxxxxxxx tcp 3001 0.0.0.0/0 # Backend port (if needed)
   ```

3. Launch EC2 instances following best practices:
   - Frontend instance: Launch on a public host for direct internet access.
   - Backend instance: Launch on a secure host that can reach MongoDB.
   ```bash
   python create_instance.py ami-xxxxxxxx t2.micro my-key-pair sg-frontend-xxxx subnet-public-xxxx  # Frontend
   python create_instance.py ami-xxxxxxxx t2.micro my-key-pair sg-backend-xxxx subnet-private-xxxx  # Backend
   ```
   Note: Ensure the backend host can reach MongoDB and any external services needed for deployment.

#### Manual EC2 Setup (Alternative)

If not using automation scripts:

1. Launch two Ubuntu EC2 instances via AWS Console.
2. Configure security groups as above.
3. SSH into each instance.

#### Configure Backend Server

1. SSH into backend instance:
   ```bash
   ssh -i /path/to/key.pem ubuntu@<backend-public-ip>
   ```

2. Update system and install Node.js:
   ```bash
   sudo apt update
   sudo apt install -y nginx git curl
   curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
   sudo apt install -y nodejs
   ```

3. Clone repository and setup backend:
   ```bash
   cd /home/ubuntu
   git clone https://github.com/UnpredictablePrashant/TravelMemory.git
   cd TravelMemory/backend
   npm install
   ```

4. Create `.env`:
   ```bash
   nano .env
   ```
   Add:
   ```env
   MONGO_URI='your-mongodb-connection-string'
   PORT=3001
   ```

5. Install PM2 and start backend:
   ```bash
   sudo npm install -g pm2
   pm2 start index.js --name travelmemory-backend
   pm2 save
   pm2 startup systemd
   ```

6. Configure nginx for backend:
   ```bash
   sudo rm /etc/nginx/sites-enabled/default
   sudo nano /etc/nginx/sites-available/travelmemory-backend
   ```
   Paste:
   ```nginx
   server {
       listen 80;
       server_name backend.your-domain.com;

       location / {
           proxy_pass http://127.0.0.1:3001;
           proxy_http_version 1.1;
           proxy_set_header Upgrade $http_upgrade;
           proxy_set_header Connection 'upgrade';
           proxy_set_header Host $host;
           proxy_cache_bypass $http_upgrade;
       }
   }
   ```
   Enable and restart nginx:
   ```bash
   sudo ln -s /etc/nginx/sites-available/travelmemory-backend /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

#### Configure Frontend Server

1. SSH into frontend instance:
   ```bash
   ssh -i /path/to/key.pem ubuntu@<frontend-public-ip>
   ```

2. Install Node.js and nginx (same as backend).

3. Clone repository and setup frontend:
   ```bash
   cd /home/ubuntu
   git clone https://github.com/UnpredictablePrashant/TravelMemory.git
   cd TravelMemory/frontend
   npm install
   ```

4. Create `.env`:
   ```bash
   nano .env
   ```
   Add:
   ```env
   REACT_APP_BACKEND_URL=http://<backend-public-ip>:3001
   ```

5. Build frontend:
   ```bash
   npm run build
   ```

6. Configure nginx for frontend:
   ```bash
   sudo rm /etc/nginx/sites-enabled/default
   sudo nano /etc/nginx/sites-available/travelmemory-frontend
   ```
   Paste:
   ```nginx
   server {
       listen 80;
       server_name your-domain.com www.your-domain.com;

       root /home/ubuntu/TravelMemory/frontend/build;
       index index.html;

       location / {
           try_files $uri /index.html;
       }
   }
   ```
   Enable and restart nginx:
   ```bash
   sudo ln -s /etc/nginx/sites-available/travelmemory-frontend /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```
<img src="images/Front-Backend-instance.png" width="700" >
### Step 4: Domain and SSL Setup

1. Add your domain to Cloudflare.
2. Create DNS records:
   - A record: `your-domain.com` -> frontend EC2 public IP
   - CNAME: `www` -> your-domain.com
   - CNAME: `backend` -> backend.your-domain.com -> backend EC2 public IP

3. Enable Cloudflare proxy.

4. Install SSL certificates:
   ```bash
   sudo apt install -y certbot python3-certbot-nginx
   sudo certbot --nginx -d your-domain.com -d www.your-domain.com
   sudo certbot --nginx -d backend.your-domain.com
   ```
   <img src="images/DNS.png" width="700" >

### Step 5: Load Balancing (Optional for High Availability)

1. Create AWS Application Load Balancers for frontend and backend.
2. Configure target groups and health checks.
3. Update DNS to point to ALB DNS names.

### Step 6: Testing and Monitoring

1. Access your domain: `https://your-domain.com`
2. Test adding trips and viewing them.
3. Check nginx logs: `sudo tail -f /var/log/nginx/access.log`
4. Monitor PM2: `pm2 monit`

### Step 7: Cleanup (Using Automation Scripts)

To stop or delete resources:
```bash
cd automation
python stop_instance.py i-xxxxxxxx
python delete_instance.py i-xxxxxxxx
python delete_security_group.py sg-xxxxxxxx
```

### Troubleshooting

- Check AWS security groups allow necessary traffic.
- Verify `.env` files have correct values.
- Ensure MongoDB connection string is accessible from EC2.
- Use `pm2 logs` to debug backend issues.
- Test API endpoints directly: `curl http://localhost:3001/hello`

## Deployment Architecture

A recommended architecture for production:

- Cloudflare -> AWS ALB -> Ubuntu EC2 instances
- nginx on each EC2 instance serves React build and proxies API requests to Node.js backend running on port `3001`
- MongoDB hosted externally or in a managed cluster

<img src="images/flow_Diag.png" width="700" >

## Notes for DevOps

- Keep the backend process managed by PM2 or systemd for automatic restart.
- Use nginx logs for troubleshooting: `/var/log/nginx/access.log` and `/var/log/nginx/error.log`.
- Use AWS security groups and Cloudflare firewall rules to restrict traffic.
- Keep `.env` values secret and never commit them to Git.
- Test the application after each deployment step.

## Database and API Notes

### MongoDB

- Use a hosted MongoDB cluster or a self-managed MongoDB server.
- The MongoDB database is already created; ensure your connection string includes the correct database name and credentials.
- Set `MONGO_URI` in `backend/.env` to allow the backend to connect.

### API Data Format

Example request body for `POST /trip`:

```json
{
  "tripName": "Incredible India",
  "startDateOfJourney": "19-03-2022",
  "endDateOfJourney": "27-03-2022",
  "nameOfHotels": "Hotel Namaste, Backpackers Club",
  "placesVisited": "Delhi, Kolkata, Chennai, Mumbai",
  "totalCost": 800000,
  "tripType": "leisure",
  "experience": "A detailed travel memory description...",
  "image": "https://example.com/image.jpg",
  "shortDescription": "India is a wonderful country with rich culture and good people.",
  "featured": true
}
```

## Deployment Documentation Recommendations

For the final submission, include:
- Steps to launch EC2 instances
- Nginx reverse proxy configuration
- Load balancer setup details
- Cloudflare DNS records
- Screenshots of each major deployment step
- A draw.io architecture diagram showing frontend, backend, load balancer, EC2 and Cloudflare
- Deployment diagram file: `DEPLOYMENT_DIAGRAM.md`


## Deliverables

- A working Travel Memory application hosted on EC2
- A custom domain configured via Cloudflare
- Deployment documentation with screenshots
- A deployment architecture diagram

## Notes

- Backend runs on port `3001` by default.
- Frontend uses `REACT_APP_BACKEND_URL` to connect to the backend.
- Update all environment values with your actual deployment endpoints before production.
