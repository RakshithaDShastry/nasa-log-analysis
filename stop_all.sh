#!/bin/bash

# Load user environment if needed
if [ -z "$HADOOP_HOME" ]; then
    source ~/.bashrc 2>/dev/null || true
fi
export JAVA_HOME=${JAVA_HOME:-/usr/lib/jvm/java-8-openjdk-amd64}
export HADOOP_HOME=${HADOOP_HOME:-/opt/hadoop}
export PATH=$HADOOP_HOME/bin:$HADOOP_HOME/sbin:$PATH

echo "=== Stopping YARN Daemons ==="
stop-yarn.sh

echo "=== Stopping HDFS Daemons ==="
stop-dfs.sh

echo "=== Checking Remaining Daemons ==="
jps

