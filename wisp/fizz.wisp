let n = parse_int(trim(read_line()?))?
var d = []
var w = []
while true {
  let l = read_line() catch _ { break }
  if trim(l) == "" { continue }
  let p = split(trim(l), " ")
  d = push(d, parse_int(p[0])?)
  w = push(w, p[1])
}
for i in range(1, n + 1) {
  var s = ""
  for j in range(len(d)) {
    if i % d[j] == 0 { s = s + w[j] }
  }
  if s == "" { print(i) } else { print(s) }
}
