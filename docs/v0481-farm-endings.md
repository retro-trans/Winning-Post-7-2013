# Farm name endings in 0.4.81

The domestic farm prompt in B42.201 asks for “Ranch” or “Farm”. The three menu tables and one local pair of pointers now show those choices in that order. The farm editor also has English labels for both pairs, including “Stallion” and “Stud”.

The original English formatter displayed both domestic suffix codes as “Farm”. The display routine now distinguishes code 1 from code 2 for the player's domestic farm (record 25). It uses a space before the ending and “R” or “F” in abbreviated names. Six double-byte characters plus “ Ranch” and the terminator take 19 bytes of the existing 23-byte buffer. Shared breeder spellings, overseas farms, duplicate checks and saved codes are unchanged.

## Verification

The muted PPSSPP preview ran the game's [choice menu](../work/ui/runs/v0481-choices.png) and both B42.202 confirmation branches with a temporary name. The first choice gave [Maple Ranch](../work/ui/runs/v0481-ranch.png) and the second gave [Maple Farm](../work/ui/runs/v0481-farm.png). The preview entered the naming flow during a 1987 race-day dialogue. It did not save the test name. The full 2014 introduction and the editor were not played through.

Racing UI, message page and generated name checks passed. The xdelta decoded against Japanese v1.02 matched the ISO byte for byte. The ISO size and 64 MB HD profile are unchanged. The updated display routine has not been tested on a physical PSP.

| File | SHA-256 |
| --- | --- |
| ISO | `7bcbf9bd13d8185b803ed8fb75191410bef9ed34e97dd58ee0f0faa5eb2d5f5c` |
| xdelta | `942752fdc668191e39ca16a9f61d206d7501edf7c6877bb708b9a8aa7ff1e0fc` |
