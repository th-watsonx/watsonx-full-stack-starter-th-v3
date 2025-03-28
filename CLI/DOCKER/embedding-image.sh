source ../../.env
echo $BE_TAG
echo $EMBEDDING_TAG
echo $EMBEDDING_BUILD_PATH
echo $REPOSITORY

podman buildx build --platform linux/amd64 -t $EMBEDDING_TAG $EMBEDDING_BUILD_PATH
podman tag $EMBEDDING_TAG $REPOSITORY:$EMBEDDING_TAG
podman push $REPOSITORY:$EMBEDDING_TAG