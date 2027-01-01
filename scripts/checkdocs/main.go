// Command checkdocs validates local Markdown file links from the repository root.
package main

import (
	"fmt"
	"io/fs"
	"log"
	"net/url"
	"os"
	"path/filepath"
	"regexp"
	"strings"
)

func checkLinks(root string) (int, error) {
	re := regexp.MustCompile(`\]\(([^)\s]+)\)`)
	count := 0
	err := filepath.WalkDir(root, func(path string, d fs.DirEntry, e error) error {
		if e != nil {
			return e
		}
		rel, err := filepath.Rel(root, path)
		if err != nil {
			return err
		}
		if d.IsDir() {
			if rel == ".git" || rel == "dist" || rel == ".tools" || rel == "evidence" || strings.HasSuffix(path, ".checkpoint") {
				return fs.SkipDir
			}
			return nil
		}
		if !strings.HasSuffix(path, ".md") {
			return nil
		}
		data, e := os.ReadFile(path)
		if e != nil {
			return e
		}
		for _, m := range re.FindAllStringSubmatch(string(data), -1) {
			u, e := url.Parse(m[1])
			if e != nil {
				return e
			}
			if u.Scheme != "" || u.Path == "" {
				continue
			}
			dest := filepath.Join(filepath.Dir(rel), filepath.FromSlash(u.Path))
			if !filepath.IsLocal(dest) {
				return fmt.Errorf("link outside repository in %s", path)
			}
			if _, e := os.Stat(filepath.Join(root, dest)); e != nil {
				return fmt.Errorf("%s links to missing %s", path, dest)
			}
			count++
		}
		return nil
	})
	return count, err
}
func main() {
	count, err := checkLinks(".")
	if err != nil {
		log.Fatal(err)
	}
	fmt.Printf("Checked %d local Markdown file links\n", count)
}
