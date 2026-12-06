# AWS EC2 Setup Guide

Use the course AWS Academy Learner Lab. Run the benchmark twice, with 4 and
8 EC2 instances, using one rank per instance. Use `t3.small` and keep all
instances in the same subnet and Availability Zone.

## 1. Start the lab and choose a key pair

1. Open the course's AWS Academy Learner Lab in Canvas, select **Start Lab**,
   and wait for the AWS indicator to turn green. Select **AWS** to open the
   console.
2. Use the preconfigured `vockey` key if it is available. In **AWS Details**
   in the lab, download the corresponding PEM file. Alternatively, create an
   EC2 key pair and download its PEM file. Keep the private key on your
   computer, outside the assignment directory.
3. Move the PEM into a private directory on your computer. On macOS or Linux,
   restrict access and set `KEY` to its path in the commands below.

   ```bash
   chmod 400 ~/.ssh/labsuser.pem
   ```

## 2. Create the security group and launch the instances

In EC2, create a security group named `csc4303-a6-sg` in your selected VPC.
After creating the group, edit its inbound rules.

| Type | Port | Source |
| --- | --- | --- |
| SSH | 22 | My IP |
| Custom TCP | 20000–20100 | The ID of `csc4303-a6-sg` itself |
| All ICMP – IPv4 (optional, for ping) | All | The ID of `csc4303-a6-sg` itself |

Launch eight **On-Demand** instances using the same VPC, a specific subnet
and this security group. Choose Ubuntu Server LTS (64-bit x86), such as
24.04 or 26.04, and `t3.small`. Assign public IPv4 addresses if you will SSH directly from
your computer. Leave **User data** empty for this SSH-based setup. Check
your Learner Lab quota and remaining budget before launch. If you cannot obtain eight same-type instances in one Availability
Zone, save the console error and contact the TA.

Record each instance's **public IPv4** for SSH and **private IPv4** for
benchmark traffic. Keep both lists in the same rank order. `t3.small` has
2 vCPUs and 2 GiB RAM. CPU credits and burst network bandwidth can affect
timings. Record the CPU credit mode and avoid other workloads during timing.
If you see unusually large differences across runs, report them with your
configuration. [AWS EC2 instance specifications](https://docs.aws.amazon.com/ec2/latest/instancetypes/gp.html) · [AWS CPU credits](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/burstable-credits-baseline-concepts.html)

## 3. Configure and upload the code

Run these commands from the assignment folder on your computer. Replace
the example IP addresses and use the path to your key. Complete
`config/my_config.py` with your student ID, name and the eight private IPs.

```bash
KEY="$HOME/.ssh/labsuser.pem"
PUBLIC_IPS=("203.0.113.10" "203.0.113.11" "203.0.113.12" "203.0.113.13" \
            "203.0.113.14" "203.0.113.15" "203.0.113.16" "203.0.113.17")
for ip in "${PUBLIC_IPS[@]}"; do
    ssh -i "$KEY" "ubuntu@$ip" 'hostname && sudo apt-get update && sudo apt-get install -y python3-numpy rsync' || break
    rsync -az --exclude='.venv/' --exclude='*.pem' --exclude='*.key' \
        --exclude='__pycache__/' --exclude='.pytest_cache/' --exclude='raw_data/' \
        --exclude='plots/' -e "ssh -i \"$KEY\"" ./ "ubuntu@$ip:~/Assignment-6/" || break
done
```

For the first connection, select the instance in EC2 and open **Connect →
In SSH client**. Use the command shown there with the local path to your PEM.
Verify the SSH host key when prompted. If SSH times out, check that port 22
permits the public IP used by your terminal. A VPN or browser proxy can make
that address differ from the browser's **My IP**. Before benchmarking,
confirm each machine is reachable and finishes the dependency installation
and upload.

## 4. Measure ping-pong RTT between two instances

Open SSH sessions to ranks 0 and 1 from your computer. On rank 0, start the
server and leave the session open.

```bash
cd ~/Assignment-6
python3 benchmark/ping_pong.py server 0.0.0.0 20000
```

On rank 1, replace the example address with rank 0's **private** address.

```bash
cd ~/Assignment-6
mkdir -p raw_data
RANK0_PRIVATE_IP=172.31.1.10
python3 benchmark/ping_pong.py client "$RANK0_PRIVATE_IP" 20000 > raw_data/pingpong_ec2.csv
```

Stop the server with Ctrl-C after the client finishes. Port 20000 will then
be available for the collective benchmark.

## 5. Measure the collectives at N=4 and N=8

From the assignment folder on your computer, using the same `KEY` and
`PUBLIC_IPS` as above, run the two sizes sequentially.

```bash
SSH4=$(printf "%s,%s,%s,%s" "${PUBLIC_IPS[@]:0:4}")
SSH8=$(printf "%s," "${PUBLIC_IPS[@]}")
SSH8=${SSH8%,}
python3 network/launcher.py --script benchmark/run_benchmark.py --size 4 --ssh-hosts "$SSH4" --key "$KEY"
python3 network/launcher.py --script benchmark/run_benchmark.py --size 8 --ssh-hosts "$SSH8" --key "$KEY"
```

The launcher uses the public addresses for SSH. Each benchmark rank
communicates using the private addresses in `config/my_config.py`. Check
that all rank statuses report `OK` before copying the results.

You can also start the benchmark manually on each rank. Use the same ordered
list of the selected private addresses on each rank, set `--size` to the
length of the list, and give each process its own `--rank`. Start all ranks
for each run within about 30 seconds of one another.

```bash
python3 benchmark/run_benchmark.py --rank 0 --size 4 --hosts 172.31.1.10,172.31.1.11,172.31.1.12,172.31.1.13
```

## 6. Download results and stop the instances

On your computer, copy the benchmark CSVs from rank 0 and the ping-pong
CSV from rank 1.

```bash
mkdir -p raw_data
FIRST_PUBLIC_IP=203.0.113.10
SECOND_PUBLIC_IP=203.0.113.11
scp -i "$KEY" "ubuntu@$FIRST_PUBLIC_IP:~/Assignment-6/raw_data/benchmark_*.csv" raw_data/
scp -i "$KEY" "ubuntu@$SECOND_PUBLIC_IP:~/Assignment-6/raw_data/pingpong_ec2.csv" raw_data/
```

Set `FIRST_PUBLIC_IP` and `SECOND_PUBLIC_IP` to the public IPv4 addresses of
ranks 0 and 1. Open the CSVs and verify that both node counts have data. The
benchmark CSV should report an EC2 instance type and Availability Zone.
Follow [README.md](README.md) for local plotting.

Stop the instances in the EC2 console and verify the state is **Stopped**.
Storage charges can continue while an instance is stopped. An automatically
assigned public IPv4 address typically changes on restart. Check your public
address list and security group before reconnecting. [AWS EC2 stop and start behavior](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/how-ec2-instance-stop-start-works.html)
