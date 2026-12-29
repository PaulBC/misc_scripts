/* Sorted-list sweep after Paul Callahan's gen2x2.c (ptbsearch), with 8x8 tiles.
   A 16x16 window of 4 tiles yields the central 8x8 four generations later.
   The tile grid shifts by (4,4) cells per pass, so two passes shift it one tile. */
#include <stdint.h>
#include <immintrin.h>
typedef struct{uint32_t pos;uint64_t v;}Tile;  /* pos = (ty<<16)+tx, biased */
#define TY 65536u
static inline __m256i up1(__m256i a){return _mm256_alignr_epi8(_mm256_permute2x128_si256(a,a,0x81),a,2);}      /* row r <- r+1 */
static inline __m256i dn1(__m256i a){return _mm256_alignr_epi8(a,_mm256_permute2x128_si256(a,a,0x08),14);}     /* row r <- r-1 */
#define X_ _mm256_xor_si256
#define A_ _mm256_and_si256
#define O_ _mm256_or_si256
static inline __m256i life1(__m256i a){
  __m256i l=_mm256_slli_epi16(a,1),r=_mm256_srli_epi16(a,1),lr=X_(l,r),u0=lr,u1=A_(l,r);
  __m256i s0=X_(lr,a),s1=O_(u1,A_(a,lr));             /* 3-cell row sums */
  __m256i p0=dn1(s0),p1=dn1(s1),t0=up1(s0),t1=up1(s1);
  __m256i x=X_(p0,t0),z=X_(x,u0),c=O_(A_(p0,t0),A_(x,u0));
  __m256i q=X_(p1,t1),w=X_(u1,c),two=X_(q,w),four=O_(O_(A_(p1,t1),A_(u1,c)),A_(q,w));
  return _mm256_andnot_si256(four,A_(two,O_(z,a)));}
static inline uint64_t evolve(uint64_t a,uint64_t b,uint64_t c,uint64_t d,int g){
  __m256i w=_mm256_set_m128i(_mm_unpacklo_epi8(_mm_cvtsi64_si128(c),_mm_cvtsi64_si128(d)),
                             _mm_unpacklo_epi8(_mm_cvtsi64_si128(a),_mm_cvtsi64_si128(b)));
  while(g--)w=life1(w);
  __m128i m=_mm256_castsi256_si128(_mm256_permute4x64_epi64(w,0x09));  /* rows 4..11 */
  m=_mm_and_si128(_mm_srli_epi16(m,4),_mm_set1_epi16(255));
  return _mm_cvtsi128_si64(_mm_packus_epi16(m,m));}
/* one pass, g<=4 generations. in needs room for a sentinel at in[n]. Returns the new count. */
static int pass(Tile*in,int n,Tile*out,int g,uint32_t back){
  int i0=0,i1=0,m=0;in[n].pos=0xffffffffu;           /* i0: lower row (pos+TY), i1: upper row (pos) */
  uint64_t a=0,b=0,c=0,d=0;uint32_t pos=0;
  if(!n)return 0;
  for(;;){
    if(!(a|b|c|d)){ if(i0>=n&&i1>=n)break;           /* jump to just left of the next tile */
      uint32_t p=i0<n?in[i0].pos-TY-1:0xffffffffu;if(i1<n&&in[i1].pos-1<p)p=in[i1].pos-1;pos=p; }
    if(in[i1].pos==pos+1){b=in[i1++].v;}else b=0;
    if(i0<n&&in[i0].pos==pos+TY+1){d=in[i0++].v;}else d=0;
    if(a|b|c|d){uint64_t v=evolve(a,b,c,d,g);if(v){out[m].pos=pos+back;out[m++].v=v;}}
    a=b;c=d;b=d=0;pos++;
  }
  return m;}
