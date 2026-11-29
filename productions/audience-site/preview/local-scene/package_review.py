"""Assemble the optional offline dependencies for the observer's local review mode."""
from pathlib import Path
import hashlib
import shutil

# Sources are the unmodified npm distributions of three@0.187.0 and @sparkjsdev/spark@2.4.0.
VENDORS = {
    'three/examples/jsm/loaders/GLTFLoader.js': '532ac726e120039acbcd6cf54328c57acbf7b438176afaa6951257126d11bff1',
    'three/examples/jsm/utils/BufferGeometryUtils.js': '7bda2a8ba836b2bcf67cb938d4b9e1bb5d1b1bc616817103ed858c0b58296ce7',
    'three/examples/jsm/utils/SkeletonUtils.js': 'b1632a703206c3d830de9fcbe515696770d04b71a15ee6b50afa6d2c3298c86f',
    'three/examples/jsm/postprocessing/Pass.js': '444b409c235ead986893c472e720da1b779a56985c7d10b279c7944b52bd61c5',
    '@sparkjsdev/spark/dist/spark.module.js': '5ae86ab35d4ceb655db486dcc336299775bb314c280d7e5b39f64e4539f8e0e9',
}

def package_review(modules, output):
    modules, output = Path(modules), Path(output)
    for name, expected in VENDORS.items():
        if hashlib.sha256((modules / name).read_bytes()).hexdigest() != expected:
            raise ValueError('LOCAL_REVIEW_DEPENDENCY_HASH_MISMATCH: ' + name)
    target = output.parent / 'local-scene'
    for name in [*VENDORS, 'three/LICENSE', '@sparkjsdev/spark/LICENSE']:
        destination = target / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(modules / name, destination)
    shutil.copyfile(Path(__file__).with_name('review.mjs'), target / 'review.mjs')
    return Path(__file__).with_name('host.js').read_text()
