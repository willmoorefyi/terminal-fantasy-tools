# Judge task

You were given a FOLDER, an EVALUATOR NAME and an OUTPUT FILE.

TASK: Judge one packet of pixel-art sprite frames by following a rubric file exactly, and write your answers as one
JSON file.

INPUTS
- Rubric (read it first, in full, and follow it exactly): <FOLDER>/rubric.md
- Packet folder: <FOLDER>/packet
- Evaluator name and output file path: as given.

EXPECTED OUTCOME: the JSON file at the output path, in exactly the schema the rubric gives, covering every frame id
and every strip listed in the packet's packet.json; then a reply of at most 6 lines: the output path and the counts
of PASS, MINOR and FAIL for frames and for strips. Do not put the JSON in your reply.

REQUIRED SKILLS: careful visual inspection of enlarged pixel art; anatomy and plausibility of a hand holding a weapon.
REQUIRED TOOLS: image viewing, file read, file write. Shell only to check that your output file parses as JSON.

MUST DO
- Open and look at every image in the packet folder, one by one (every fNN.png and every s_*.png), with your image
  viewing tool. Write the description for a frame before you answer its questions.
- Judge only from what is drawn in these images. Be strict, as the rubric says.
- If you cannot open an image, say so in that frame's reason and give it the verdict FAIL; do not guess.
- Validate that your output file is well-formed JSON before you reply.
- State assumptions and proceed; never ask clarification questions. Return `BLOCKED: <question>` only if you cannot
  continue at all.

MUST NOT DO
- Do not list, open or search any file or folder other than the rubric file and the files inside the packet folder.
  In particular do not look at parent or sibling folders, other verdict files, or any repository.
- Do not write anything except the one output file. Do not edit the packet.
- Do not run code that analyses, measures or compares the images; judge by looking.
