# Reference implementation and data provenance

The original HOCGV reference implementation is by Federico Sichetti and collaborators, pinned at56d8cf8ac14e27cd10a1621692bdfa8be9c4d878 from https://gitlab.com/fsichetti/hocgv. Its GNU LGPL3 notice is preserved in third_party/hocgv-LICENSE.txt. The portability/instrumentation script produces a separately recorded local overlay; it does not edit the acquired checkout. Generated library sources and compiled probe remain private and are not bundled here.

The benchmark archive is acquired separately through Git LFS and verified against SHA256c2304adb00d11db741e4f539b90231bee2ed88bd669439fe96e7f0dc39141dcb. Public manifest fields identify files and sampled rows with hashes; full archive/control-point data remains in ignored sources/. The acquired paper PDF also remains private and is cited by URL.

The maintained hocgv-miso successor was inspected only. It is not the executable used or redistributed here, and no compatibility or performance claim is made from that inspection.
