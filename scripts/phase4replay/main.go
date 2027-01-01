// Command phase4replay derives a new bundle from an independently pinned source.
package main

import (
	"encoding/json"
	"github.com/trungvt1108/RunWitness/incidents"
	"github.com/trungvt1108/RunWitness/internal/bundle"
	"github.com/trungvt1108/RunWitness/internal/model"
	"log"
	"os"
	"path/filepath"
)

func main() {
	if len(os.Args) != 4 {
		log.Fatal("INPUT OUTPUT TRUSTED_MANIFEST_SHA256")
	}
	dir, out, digest := os.Args[1], os.Args[2], os.Args[3]
	read := func(name string) []byte {
		b, e := model.Read(filepath.Join(dir, name), model.MaxFile)
		if e != nil {
			log.Fatal(e)
		}
		return b
	}
	manifest := read("manifest.json")
	if !model.Hex.MatchString(digest) || model.Digest(manifest) != digest {
		log.Fatal("untrusted input")
	}
	var m struct{ Files map[string]string }
	if e := json.Unmarshal(manifest, &m); e != nil {
		log.Fatal(e)
	}
	for _, name := range []string{"source.json", "incident.json"} {
		if model.Digest(read(name)) != m.Files[name] {
			log.Fatal("modified " + name)
		}
	}
	var s model.Source
	var p incidents.Pack
	if e := model.Decode(read("source.json"), &s); e != nil {
		log.Fatal(e)
	}
	if e := s.Validate(); e != nil {
		log.Fatal(e)
	}
	if e := model.Decode(read("incident.json"), &p); e != nil {
		log.Fatal(e)
	}
	if e := p.Validate(); e != nil {
		log.Fatal(e)
	}
	c, e := bundle.Save(out, s, p)
	if e != nil {
		log.Fatal(e)
	}
	log.Println("Derived bundle", c.Digest, c.Report.Decision, c.Report.Completeness)
}
