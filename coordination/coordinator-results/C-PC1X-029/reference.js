// C-PC1X-029: read-only, no conversion or authority inferred.
function display(bytes, compatible, width) {
  if (compatible !== true) return {state:"unknown_context",hex:null};
  if (bytes == null) return {state:"missing",hex:null};
  const invalid = {state:"invalid",hex:null};
  // Only widths observed in atlas v0.14; extend explicitly with atlas revision.
  if ((width !== 1 && width !== 2) || !Array.isArray(bytes) || bytes.length !== width) return invalid;
  const hex = [];
  for (let i=0;i<width;i++) {
    if (!Object.prototype.hasOwnProperty.call(bytes,i)) return invalid;
    const b=bytes[i];
    if (!Number.isInteger(b)||b<0||b>255) return invalid;
    hex.push(b.toString(16).toUpperCase().padStart(2,"0"));
  }
  return {state:"observed_raw",hex:hex.join(" ")};
}
const cases = [
 [[0],true,1,"observed_raw","00"], [[0,255],true,2,"observed_raw","00 FF"],
 [null,true,1,"missing",null], [[0],false,1,"unknown_context",null],
 [[0],null,1,"unknown_context",null], [[256],true,1,"invalid",null],
 [["0"],true,1,"invalid",null], [[0],true,2,"invalid",null],
 [[],true,0,"invalid",null], [[1.5],true,1,"invalid",null],
 [Array(1),true,1,"invalid",null], [[0,,],true,2,"invalid",null],
 [[1,2,3],true,3,"invalid",null], [[-1],true,1,"invalid",null],
 [[null],true,1,"invalid",null], [[255,0],true,2,"observed_raw","FF 00"]
];
for (const [b,c,w,s,h] of cases) {
 const v=display(b,c,w);
 if(v.state!==s||v.hex!==h) throw Error("case failed");
}

