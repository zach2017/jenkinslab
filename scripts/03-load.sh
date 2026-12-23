#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
owned
kind load docker-image env-jenkins:lab env-java:lab python:lab env-builder:lab env-app:lab --name "$cluster"
