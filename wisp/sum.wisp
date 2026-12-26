var s = 0
var c = 0
while true {
  let l = read_line() catch _ { break }
  if trim(l) == "" { continue }
  let n = parse_int(trim(l)) catch _ {
    c = c + 1
    continue
  }
  s = s + n
}
print(s, c)
