"""FIPS 197 example, NIST SP 800-38A F.1.1 and OpenSSL differential tests."""
from random import Random
from subprocess import check_output

examples = [
    ('000102030405060708090a0b0c0d0e0f', '00112233445566778899aabbccddeeff', '69c4e0d86a7b0430d8cdb78070b4c55a'),
    ('0'*32, '0'*32, '66e94bd4ef8a2c3b884cfa59ca342b2e'),
]
for pt, ct in [
    ('6bc1bee22e409f96e93d7e117393172a', '3ad77bb40d7a3660a89ecaf32466ef97'),
    ('ae2d8a571e03ac9c9eb76fac45af8e51', 'f5d3d58503b9699de785895a96fdbaaf'),
    ('30c81c46a35ce411e5fbc1191a0a52ef', '43b1cd7f598ece23881b00e3ed030688'),
    ('f69f2445df4f9b17ad2b417be66c3710', '7b0c785e27e8ad3f8223207104725dd4'),
]:
    examples.append(('2b7e151628aed2a6abf7158809cf4f3c', pt, ct))


def encrypt(key, data):
    return check_output(['openssl', 'enc', '-aes-128-ecb', '-nopad', '-nosalt', '-K', key],
                        input=bytes.fromhex(data)).hex()


def emit(reset=0, start=0, key='0', block='0', step=0, done=0, result='0'):
    status = (int(step != 0) << 5) | (done << 4) | step
    file.write(f'{reset} {start} {key} {block} {status:02x}{result.zfill(32)}\n')


if __name__ == '__main__':
    rng = Random(197)
    for key, pt, ct in examples:
        assert encrypt(key, pt) == ct
    print('First block', examples[0][1], '->', examples[0][2])
    for _ in range(128):
        key = rng.randbytes(16).hex()
        pt = rng.randbytes(16).hex()
        examples.append((key, pt, encrypt(key, pt)))
    with open('build/vectors.txt', 'w') as file:
        emit(reset=1, start=1)
        prev = '0'
        for idx, (key, pt, ct) in enumerate(examples):
            if idx == 2:
                for step in range(1, 11):
                    emit(start=1, key=key, block=pt, step=1, result=prev)
                    for k in range(2, step+1):
                        emit(step=k, result=prev)
                    emit(reset=1, start=1)
                    prev = '0'
            emit(start=1, key=key, block=pt, step=1, result=prev)
            for k in range(2, 11):
                emit(start=int(k == 5), step=k, result=prev)
            emit(start=idx % 2, done=1, result=ct)
            prev = ct
        # Keep start asserted for two complete transactions. Even the last
        # busy edge must ignore unrelated data. Test the stored output during
        # a long idle gap and give reset priority over a simultaneous start.
        for key, pt, ct in examples[:2]:
            emit(start=1, key=key, block=pt, step=1, result=prev)
            for k in range(2, 11):
                emit(start=1, key='f'*32, block='a'*32, step=k, result=prev)
            emit(start=1, key='f'*32, block='a'*32, done=1, result=ct)
            prev = ct
        for i in range(32):
            emit(key=examples[i][0], block=examples[i][1], result=prev)
        emit(reset=1, start=1, key=key, block=pt)
        for _ in range(12):
            emit()
    print('6 known answers and 128 deterministic OpenSSL comparisons')
    print('10 abort positions, busy-start rejection and consecutive requests')
    print('Held start: 2 more completions, 32 idle clocks, reset priority and 12 quiet clocks')
