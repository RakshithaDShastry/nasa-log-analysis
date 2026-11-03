#!/bin/bash
set -e

# Load user environment if needed
if [ -z "$HADOOP_HOME" ]; then
    source ~/.bashrc 2>/dev/null || true
fi
export JAVA_HOME=${JAVA_HOME:-/usr/lib/jvm/java-8-openjdk-amd64}
export HADOOP_HOME=${HADOOP_HOME:-/opt/hadoop}
export PATH=$HADOOP_HOME/bin:$HADOOP_HOME/sbin:$PATH

echo "=== Starting SSH Service ==="
sudo service ssh start

echo "=== Starting HDFS Daemons ==="
start-dfs.sh

echo "=== Starting YARN Daemons ==="
start-yarn.sh

echo "=== Checking Running Hadoop Daemons ==="
jps

