import test from 'node:test';
import assert from 'node:assert/strict';
import {LEGACY_PUBLIC_COMMIT,publicBoundaryPolicy} from './public-access-journey.mjs';

test('only an observational smoke of the exact old release is non-acceptance evidence',()=>{
  assert.deepEqual(publicBoundaryPolicy({mode:'smoke',release:LEGACY_PUBLIC_COMMIT}),
    {enforceBoundary:false,observationOnly:true,scope:'OBSERVED_LEGACY_RELEASE_ONLY'});
});
test('a pinned release always requires the public boundary, including the old commit',()=>{
  assert.equal(publicBoundaryPolicy({mode:'release',release:LEGACY_PUBLIC_COMMIT}).enforceBoundary,true);
});
test('a local candidate always requires the public boundary',()=>{
  assert.equal(publicBoundaryPolicy({mode:'local_candidate',release:LEGACY_PUBLIC_COMMIT}).enforceBoundary,true);
});
test('any other observed release must satisfy the boundary and malformed identity is refused',()=>{
  assert.equal(publicBoundaryPolicy({mode:'smoke',release:'a'.repeat(40)}).enforceBoundary,true);
  assert.throws(()=>publicBoundaryPolicy({mode:'smoke',release:'unknown'}));
  assert.throws(()=>publicBoundaryPolicy({mode:'anything',release:LEGACY_PUBLIC_COMMIT}));
});
