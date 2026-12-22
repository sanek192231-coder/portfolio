mux () 
{ 
    ffmpeg -y -loglevel error -framerate 30 -i $1/%04d.jpg -i clip/src.mp4 -filter_complex "[1:a]atrim=start=65.9667:end=78.3933,asetpts=PTS-STARTPTS[a];[1:a]atrim=start=82.0667:end=84.9667,asetpts=PTS-STARTPTS[b];[a][b]acrossfade=d=0.06:c1=tri:c2=tri,afade=t=in:d=0.03,afade=t=out:st=13.3:d=1.7:curve=hsin[ao]" -map 0:v -map "[ao]" -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -profile:v high -movflags +faststart -c:a aac -b:a 256k -t 15 $2
}
