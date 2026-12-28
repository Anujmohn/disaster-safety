# Offline Mesh Chat Architecture

The Offline Mesh Chat enables peer-to-peer emergency messaging on Android devices without internet or cellular connectivity, combining **Bluetooth Low Energy (BLE)** and **Wi-Fi Direct**.

## Components

- **Frontend (`frontend/src/`):**
  - `hooks/useMeshChat.ts`: Shared state and lifecycle hook for peer discovery, direct/broadcast messaging, SOS alerts, and diagnostics polling.
  - `services/bleChatService.ts`: Capacitor plugin bridge (`BleChat`) and web fallback/mock handling.
  - `screens/MobileChatScreen.tsx` & `screens/ChatScreen.tsx`: Native mobile and web UIs.
- **Android Native (`frontend/android/app/src/main/java/com/disastersafety/app/`):**
  - `BleChatPlugin.kt`: Capacitor plugin coordinating BLE GATT advertising/scanning (Service UUID `0000d15a-0000-1000-8000-00805f9b34fb`), peer handshakes, message routing, and TTL enforcement.
  - `BleMeshForegroundService.kt`: Keeps mesh relay active in the background.
  - `WifiDirectManager.kt`: High-throughput Wi-Fi Direct peer link and socket transport.
  - `MeshCryptoEngine.kt`: End-to-end encryption and authentication engine.
  - `MeshKeyStorage.kt`: Persistent device identity keypair storage.
  - `MeshMessageQueue.kt`: Store-and-forward queue for offline/unreachable peers.
  - `MeshParticipantDirectory.kt`: Tracks known peers, public keys, hop counts, and reachability.

## Encryption & Authentication Workflow (`MeshCryptoEngine.kt`)

1. **Key Agreement:** Each device maintains an elliptic-curve identity keypair on **NIST P-256 (`secp256r1`)**. Direct sessions derive a shared secret via **ECDH**.
2. **Key Derivation:** **RFC 5869 HKDF-SHA-256** (`salt = "disaster-mesh-e2ee-v1"`) derives two independent 256-bit keys:
   - `aesKey` (`info = "disaster-mesh-aes-gcm-key"`) for payload encryption.
   - `ackKey` (`info = "disaster-mesh-ack-auth-key"`) for delivery acknowledgement authentication.
3. **Authenticated Encryption (Direct Messages):** **AES-256-GCM** with a 12-byte random IV, 128-bit authentication tag, and Additional Authenticated Data (AAD).
4. **Broadcast / SOS Signing:** Public broadcasts and Emergency SOS messages are signed using **ECDSA** with the sender's identity key so any receiving node can verify authenticity.

## Multihop Routing & Message Expiry

- Messages are forwarded across intermediate peers with hop tracking (`hopCount`) and deduplication by message ID.
- Standard messages expire after **2 minutes** (`MESSAGE_TTL_MS = 120_000L`); Emergency SOS messages expire after **5 minutes** (`SOS_TTL_MS = 300_000L`).
- Unreachable destinations are held in `MeshMessageQueue` until a route or peer becomes available.

## Acknowledgements

- **Custody / Relay:** Intermediate nodes confirm receipt/forwarding (`sending` -> `relaying` / `forwarding` / `queued`).
- **Delivery Acknowledgement:** The target recipient returns an authenticated ACK verified with constant-time **HMAC-SHA-256** using the derived `ackKey`, updating status to `delivered`.
