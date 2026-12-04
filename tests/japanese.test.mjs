import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'
import { detectFileFormat, readDocument, readJwcDocument } from 'ezjww'

const root = new URL('../fixtures/', import.meta.url)
const manifest = JSON.parse(readFileSync(new URL('manifest.json', root), 'utf8'))

function closeTo(measured, expected, tolerance) {
  assert.ok(Math.abs(measured - expected) <= tolerance, `${measured} vs ${expected} ±${tolerance}`)
}

for (const [name, item] of Object.entries(manifest)) {
  if (item.group !== 'jww-jwc') continue
  test(name, () => {
    const bytes = readFileSync(new URL(name, root))
    const jwc = name.endsWith('.jwc')
    const read = jwc ? readJwcDocument : readDocument
    const expected = item.expected
    const tolerance = item.absolute_tolerance
    if (expected.error) {
      assert.throws(() => read(bytes), error => String(error).includes(expected.error))
      return
    }
    assert.equal(detectFileFormat(bytes), jwc ? 'jwc' : 'jww')
    const doc = read(bytes)
    const counts = {}
    for (const entity of doc.entities) counts[entity.type] = (counts[entity.type] ?? 0) + 1
    assert.deepEqual(counts, expected.types)
    assert.deepEqual(doc.entities.filter(e => e.type === (jwc ? 'text' : 'TEXT')).map(e => e.content), expected.text)
    if (jwc) {
      assert.equal(doc.profile_id, expected.profile)
      const line = doc.entities.find(e => e.type === 'line')
      assert.equal(doc.entities.find(e => e.type === 'arc').is_full_circle, expected.full_circle)
      closeTo(Math.hypot(line.end.x - line.start.x, line.end.y - line.start.y), expected.line_length, tolerance)
      closeTo(bytes.readFloatLE(2429) - bytes.readFloatLE(2421), expected.line_length, tolerance)
      return
    }
    if (expected.paper) assert.equal(doc.header.paper_size, expected.paper)
    for (const [group, scale] of Object.entries(expected.group_scales)) {
      assert.equal(doc.header.layer_groups[group].scale, scale)
    }
    for (const [group, names] of Object.entries(expected.layers ?? {})) {
      assert.deepEqual(doc.header.layer_groups[group].layers.slice(0, names.length).map(x => x.name), names)
    }
    for (const [group, bounds] of Object.entries(expected.bounds ?? {})) {
      const lines = doc.entities.filter(e => e.type === 'LINE' && e.base.layer_group === Number(group)
        && (expected.bounds_layer === undefined || e.base.layer === expected.bounds_layer))
      const xs = lines.flatMap(e => [e.start_x, e.end_x])
      const ys = lines.flatMap(e => [e.start_y, e.end_y])
      const measured = [Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys)]
      const scale = doc.header.layer_groups[group].scale
      measured.forEach((value, axis) => {
        closeTo(value, bounds[axis], tolerance)
        closeTo(value * scale, expected.model_bounds[group][axis], tolerance)
      })
    }
    for (const [type, radii] of Object.entries(expected.radii ?? {})) {
      doc.entities.filter(e => e.type === type).forEach((e, i) => {
        closeTo(e.radius, radii[i], tolerance)
        if (expected.model_radius) {
          closeTo(e.radius * doc.header.layer_groups[e.base.layer_group].scale, expected.model_radius, tolerance)
        }
      })
    }
    if (expected.hidden_group !== undefined) {
      assert.equal(doc.header.layer_groups[expected.hidden_group].state, 0)
      assert.ok(doc.entities.some(e => e.base.layer_group === expected.hidden_group))
    }
    if (expected.block_references) {
      assert.equal(doc.validation.resolved_references, expected.block_references)
      assert.equal(doc.validation.has_unresolved, false)
      assert.deepEqual(doc.entities.filter(e => e.type === 'TEXT').slice(0, 3).map(e => e.angle), expected.angles)
    }
  })
}
