ARG BASE_IMAGE
ARG BASE_VERSION
FROM ${BASE_IMAGE}:${BASE_VERSION}
ARG IMAGE_VERSION
LABEL org.opencontainers.image.version="${IMAGE_VERSION}"
COPY hello.txt /hello.txt
USER 65532:65532
ENTRYPOINT ["/bin/sh", "-c", "cat /hello.txt"]
