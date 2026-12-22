# Imported source snapshots

MotionStride is imported into the repository root as the working Android project. The upstream README is preserved at docs/upstream/MOTIONSTRIDE_README.md; the upstream workflow source is preserved under upstream/MotionStride/.github/ and is not an active workflow in this repository.

Reference projects are preserved as separate trees under third_party/. The exact upstream commit IDs used for the import are:

- MotionStride: https://github.com/Taveszfito/MotionStride.git @ 9bd205b3767c14e6bb625304bc260dc359309469
- ZeroFG-Android: https://github.com/sos19941015/zeroFG-Andriod.git @ 866025de4823af4fa0106a2b8e0836ae33273cda
- Bloodframe: https://github.com/ducvd89/bloodframe.git @ f4ac713aef58d9403a136e179b3b0d163d85eb66
- raw_cast: https://github.com/shiyori/raw_cast.git @ a07f206046777cfd281283c5ef820d1dc04ed48e

The MotionStride import commit is retained in this repository's Git history. Subsequent modifications are documented in the commit history and the low-latency audit.
