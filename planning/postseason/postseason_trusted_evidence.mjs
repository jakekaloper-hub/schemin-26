/** Verifies attestations from separately enrolled authorities, never signs or trusts a self hash.
 * Public keys are supplied from an operator-controlled trust store, not the evidence bundle.
 * A signature authenticates the custodian's attestation, not an ESPN-issued signature.
 */
import crypto from 'node:crypto';
import {digest,bindPostseasonIssue} from './postseason_event_folio_binding.mjs';
const roles={QUALIFICATION:'ESPN_GATEWAY_CUSTODIAN',PAIRING:'ESPN_GATEWAY_CUSTODIAN',RESULT:'ESPN_GATEWAY_CUSTODIAN',POOL_POLICY:'ATLAS_WORLD_TECH_AUTHORITY',DRAW_PRECOMMIT:'CEREMONIAL_PRECOMMIT_CUSTODIAN'};
const domain='SCHEMIN26_POSTSEASON_EVIDENCE_V1';
export function signingPayload(record,role){
 return Buffer.from(domain+'|'+role+'|'+record.kind+'|'+record.sha256,'utf8');
}
export function createTrustVerifier(trust,attestations){
 if(!trust||trust.status!=='OPERATOR_ENROLLED_TRUST_STORE'||!Array.isArray(trust.keys)||!Array.isArray(attestations))throw Error('External trust store required');
 const keys=new Map();const fingerprints=new Set();
 for(const k of trust.keys){
  if(!Object.values(roles).includes(k.role)||!k.key_id||keys.has(k.key_id))throw Error('Invalid trust key');
  const pub=crypto.createPublicKey(k.public_key_pem);
  if(pub.asymmetricKeyType!=='ed25519')throw Error('Ed25519 key required');
  const fingerprint=crypto.createHash('sha256').update(pub.export({type:'spki',format:'der'})).digest('hex');
  if(fingerprints.has(fingerprint))throw Error('Authority keys must be distinct');
  fingerprints.add(fingerprint);keys.set(k.key_id,{...k,pub});
 }
 const rows=new Map();
 for(const a of attestations){if(rows.has(a.record_sha256))throw Error('Duplicate attestation');rows.set(a.record_sha256,a);}
 function verify(record){
  try{
   const {sha256,...body}=record;if(sha256!==digest(body))return false;
   const a=rows.get(sha256),role=roles[record.kind];if(!a||!role||a.role!==role)return false;
   const k=keys.get(a.key_id);if(!k||k.role!==role)return false;
   if(typeof a.signature_base64!=='string')return false;
   return crypto.verify(null,signingPayload(record,role),k.pub,Buffer.from(a.signature_base64,'base64'));
  }catch{return false;}
 }
 return {verifyEvidence:verify,verifyDrawPrecommit:verify};
}
export function bindWithTrustedAttestations(bundle,{week,trust,attestations}){
 const verifiers=createTrustVerifier(trust,attestations);
 return bindPostseasonIssue(bundle,{week,...verifiers,testMode:false});
}
